import spacy
import json
import re
from playwright.async_api import async_playwright
import asyncio
from typing import Dict, Any, Union, List
from collections import deque
import logging
import requests
import asyncio
import json
import logging
from datetime import datetime
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup
import spacy
from collections import deque
import random
from playwright.async_api import async_playwright
from dataclasses import asdict, is_dataclass
from serpapi import GoogleSearch, serp_api_client_exception
from tavily import TavilyClient
from asyncio import Semaphore
import os
from dotenv import load_dotenv
from concurrent.futures import ProcessPoolExecutor
from pydantic import BaseModel
from crawler_service import link_crawler
from ollama import AsyncClient
import aiohttp
from llm.call_ai import QWEN_LLM, SMOLL_LLM

# Enhanced logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
SERP_KEY = os.getenv("SERP_API_KEY")
TAVILY_KEY = os.getenv("TAVILY_API_KEY")
SERPER_KEY = os.getenv("SERPER_API_KEY")

if not SERP_KEY or not TAVILY_KEY or not SERPER_KEY:
    raise Exception("Either tavily or Serp api keys are not set!")

RATE_LIMIT_SEMAPHORE = Semaphore(3)
SEARCH_SEMAPHORE = Semaphore(2)

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_KEY:
    raise Exception("GEMINI KEY not set")

qwen_instance = QWEN_LLM(temperature=0.1, num_predict=2000)

async def run_gemma(user_input: str) -> str:
    """Run Gemma operation using the official Ollama AsyncClient."""
    try:
        client = AsyncClient()
        response = await client.generate(
            model="gemma3",
            prompt=user_input,
            options={
                "temperature": 0.7,
                "num_predict": 2000
            }
        )
        return response.get("response", "")
    except Exception as e:
        logger.error(f"Gemma operation failed: {e}")
        raise

class AsyncGeminiClient:
    def __init__(self, api_key: str=GEMINI_KEY):
        self.api_key = api_key
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
        self.headers = {
            "Content-Type": "application/json",
        }
        
    async def generate_content(self, prompt: str, max_retries: int = 3) -> str:
        """Generate content with async requests and retry logic"""
        data = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 1024,
            },
        }
        
        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    url = f"{self.api_url}?key={self.api_key}"
                    async with session.post(url, headers=self.headers, json=data) as response:
                        if response.status == 200:
                            response_json = await response.json()
                            logger.info(f"Gemini response (attempt {attempt + 1}): {response_json}")
                            
                            # Extract text from response
                            try:
                                return response_json["candidates"][0]["content"]["parts"][0]["text"]
                            except (KeyError, IndexError) as e:
                                logger.error(f"Error parsing Gemini response: {e}")
                                return f"Gemini response parsing error: {e}"
                                
                        elif response.status == 429:  # Rate limit
                            wait_time = (2 ** attempt) + 1
                            logger.warning(f"Gemini rate limited, waiting {wait_time}s (attempt {attempt + 1})")
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            error_text = await response.text()
                            logger.error(f"Gemini API error {response.status}: {error_text}")
                            if attempt == max_retries - 1:
                                return f"Gemini API error after {max_retries} attempts: {response.status}"
                            
            except asyncio.TimeoutError:
                logger.warning(f"Gemini timeout (attempt {attempt + 1})")
                if attempt == max_retries - 1:
                    return "Gemini timeout after maximum retries"
                await asyncio.sleep(2 ** attempt)
                
            except Exception as e:
                logger.error(f"Gemini request failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    return f"Gemini failed after {max_retries} attempts: {str(e)}"
                await asyncio.sleep(2 ** attempt)
        
        return "Gemini failed after all retry attempts"

def to_serializable(obj):
    if is_dataclass(obj):
        return asdict(obj)
    elif isinstance(obj, list):
        return [to_serializable(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}
    return obj

async def stringify_crawl_for_prompt(crawl_data):
    """
    Converts a single CrawlHolder object into a well-structured string
    for use in an LLM prompt.

    Args:
        crawl_data (CrawlHolder): An object containing the crawl data.

    Returns:
        str: A formatted string containing the crawl's data.
    """
    if not crawl_data:
        return "Search Data Not Available."
    
    formatted_string = f"""
            
            URL: {crawl_data.url}
            Title: {crawl_data.title}
            Extracted At: {crawl_data.extracted_at}

            Summary (AI):
            {crawl_data.ai_summary}

            Snippet:
            {crawl_data.snippet}
            
            {crawl_data.content_analysis}
            
            {crawl_data.main_content}
        """
        
    return formatted_string

class SerpApiSearch:
    def __init__(self, num_results: int = 10, 
                 api_key: str = SERP_KEY):
        self.api_key = api_key
        self.num_results = num_results
        
    async def search_query(self, query: str) -> Dict[str, Any]:
        async with SEARCH_SEMAPHORE:
            params = {
                "api_key": self.api_key,
                "engine": "google",
                "q": query,
                "google_domain": "google.com",
                "num": self.num_results,
                "gl": "us",
                "hl": "en"
            }

            search = GoogleSearch(params)
            return await asyncio.to_thread(search.get_dict)

class TavilyApiSearch:
    def __init__(self, api_key: str = TAVILY_KEY):
        self.api_key = api_key
        self.tavily_client = TavilyClient(api_key=self.api_key)
        
    async def search_tavily(self, query: str) -> Dict[str, Any]:
        async with SEARCH_SEMAPHORE:
            return await asyncio.to_thread(self.tavily_client.search, query= query, time_range="year", max_results=5)

class EnhancedMentalHealthCrawler:
    def __init__(self, saving:bool=False):
        self.nlp = None
        self.visited_urls = set()
        self.data = []
        self.priority_queue = deque()
        self.regular_queue = deque()
        self.content_rich_found = 0
        self.session = None
        self.playwright = None
        self.browser = None
        self.saving = saving
        
        # Enhanced content keywords for better filtering
        self.mental_health_keywords = {
            'primary': [
                'mental health', 'depression', 'anxiety', 'therapy', 'counseling',
                'psychiatry', 'psychology', 'bipolar', 'schizophrenia', 'PTSD',
                'trauma', 'stress', 'wellness', 'mindfulness', 'meditation',
                'suicide prevention', 'crisis intervention', 'mental illness'
            ],
            'secondary': [
                'treatment', 'medication', 'support', 'recovery', 'resilience',
                'coping', 'emotional', 'behavioral', 'cognitive', 'therapeutic',
                'clinical', 'diagnosis', 'symptoms', 'disorder', 'condition'
            ]
        }
        
        # Quality domains for mental health content
        self.quality_domains = [
            'nimh.nih.gov', 'mentalhealth.gov', 'nami.org', 'apa.org',
            'healthline.com', 'mayoclinic.org', 'webmd.com', 'verywellmind.com',
            'psycom.net', 'mhanational.org', 'samhsa.gov', 'cdc.gov'
        ]
        
        # Content-rich selectors (inspired by Apify's approach)
        self.content_selectors = [
            'article', 'main', '[role="main"]', '.content', '.article-content',
            '.post-content', '.entry-content', '.page-content', '.article-body',
            '.text-content', 'section[class*="content"]', 'div[class*="article"]'
        ]
        
        # Elements to remove (enhanced from Apify's approach)
        self.remove_selectors = [
            'nav', 'footer', 'script', 'style', 'noscript', 'svg',
            'img[src^="data:"]', '[role="alert"]', '[role="banner"]',
            '[role="dialog"]', '[role="alertdialog"]', '[aria-modal="true"]',
            '.advertisement', '.ads', '.ad', '.promo', '.social-share',
            '.cookie-banner', '.newsletter-signup', '.sidebar', '.related-posts'
        ]

    async def initialize(self):
        """Initialize spaCy model and browser"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load spaCy model: {e}")
            
        # Initialize Playwright for dynamic content
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=True,
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--disable-extensions',
                    '--disable-plugins',
                    '--disable-images',
                    '--disable-javascript-harmony-shipping',
                    '--disable-wake-on-wifi',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            logger.info("Playwright browser initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Playwright: {e}")

    async def fetch_with_playwright(self, url, max_retries=3):
        """Enhanced page fetching with Playwright for dynamic content"""
        for attempt in range(max_retries):
            try:
                context = await self.browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                page = await context.new_page()
                
                # Block unnecessary resources to speed up loading
                await page.route("**/*.{png,jpg,jpeg,gif,webp,svg,css,font,woff,woff2}", lambda route: route.abort())
                
                # Navigate to page with extended timeout
                response = await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                
                if response and response.status == 200:
                    # Wait for content to load and click expandable elements
                    await page.wait_for_timeout(2000)
                    
                    # Click expandable elements (like Apify does)
                    try:
                        expandable_elements = await page.query_selector_all('[aria-expanded="false"]')
                        for element in expandable_elements[:5]:  # Limit to first 5
                            await element.click()
                            await page.wait_for_timeout(500)
                    except:
                        pass
                    
                    # Wait a bit more for dynamic content
                    await page.wait_for_timeout(3000)
                    
                    # Get page content
                    content = await page.content()
                    title = await page.title()
                    
                    await context.close()
                    return content, title, response.status
                    
                await context.close()
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    
        return None, None, None

    def extract_content_intelligently(self, soup, url):
        """Enhanced content extraction using multiple strategies"""
        # Remove unwanted elements first
        for selector in self.remove_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Try to find main content using various selectors
        content_text = ""
        
        # Strategy 1: Look for article/main content
        for selector in self.content_selectors:
            content_elements = soup.select(selector)
            if content_elements:
                for element in content_elements:
                    text = element.get_text(strip=True, separator=' ')
                    if len(text) > len(content_text):
                        content_text = text
                        break
                if content_text:
                    break
        
        # Strategy 2: If no main content found, look for paragraphs in content areas
        if not content_text or len(content_text) < 500:
            paragraphs = soup.find_all('p')
            content_parts = []
            for p in paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 50:  # Filter out short paragraphs
                    content_parts.append(text)
            content_text = ' '.join(content_parts)

        body = soup.find('body')
        if body:
            body_content = body.get_text(strip=True, separator=' ')
        
        # Clean up the text
        content_text = re.sub(r'\s+', ' ', content_text).strip()
        
        main_content = content_text
        return main_content, body_content

    def is_content_rich(self, content, title, url):
        """Enhanced content quality assessment"""
        if not content or len(content) < 200:
            return False, 0.0
            
        content_lower = content.lower()
        title_lower = title.lower() if title else ""
        domain = urlparse(url).netloc.lower()
        
        # Domain-based scoring
        domain_score = 0.0
        for quality_domain in self.quality_domains:
            if quality_domain in domain:
                domain_score = 1.0
                logger.info(f"Domain-based match for mental health content: {domain}")
                break
        
        # Keyword scoring
        primary_matches = sum(1 for keyword in self.mental_health_keywords['primary'] 
                            if keyword in content_lower)
        secondary_matches = sum(1 for keyword in self.mental_health_keywords['secondary'] 
                              if keyword in content_lower)
        title_matches = sum(1 for keyword in self.mental_health_keywords['primary'] 
                          if keyword in title_lower)
        
        # Calculate content richness score
        content_score = (primary_matches * 0.3 + secondary_matches * 0.1 + title_matches * 0.2)
        length_bonus = min(len(content) / 5000, 0.3)  # Bonus for longer content
        
        total_score = domain_score + content_score + length_bonus
        
        if total_score > 0.5 or primary_matches >= 3:
            logger.info(f"Content-rich keyword match: {primary_matches} content keywords, {title_matches} title keywords")
            return True, min(total_score, 1.0)
            
        return False, total_score

    def extract_links(self, soup, base_url, current_depth, max_depth=5):
        """Enhanced link extraction with depth control"""
        if current_depth >= max_depth:
            return []
            
        links = []
        base_domain = urlparse(base_url).netloc
        
        # Priority patterns for mental health content
        priority_patterns = [
            r'/health', r'/mental', r'/depression', r'/anxiety', r'/therapy',
            r'/treatment', r'/support', r'/wellness', r'/counseling', r'/psychology'
        ]
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            parsed_url = urlparse(full_url)
            
            # Filter links
            if (parsed_url.netloc == base_domain and 
                full_url not in self.visited_urls and
                not any(skip in full_url.lower() for skip in 
                       ['#', 'javascript:', 'mailto:', 'tel:', '.pdf', '.jpg', '.png'])):
                
                # Check if it's a priority link
                is_priority = any(re.search(pattern, full_url, re.I) for pattern in priority_patterns)
                
                links.append({
                    'url': full_url,
                    'text': link.get_text(strip=True)[:100],
                    'is_priority': is_priority,
                    'depth': current_depth + 1
                })
        
        return links

    async def process_page(self, url, depth=0):
        """Enhanced page processing with better content extraction"""
        if url in self.visited_urls:
            return
            
        self.visited_urls.add(url)
        logger.info(f"Processing page: {url}")
        
        try:
            # Use Playwright for better dynamic content handling
            html_content, title, status_code = await self.fetch_with_playwright(url)
            
            if not html_content:
                logger.warning(f"Failed to load page {url}")
                return
                
            if status_code != 200:
                logger.warning(f"Failed to load page {url}: Status {status_code}")
                return
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract content using enhanced methods
            content, body_content = self.extract_content_intelligently(soup, url)
            
            if not content or not body_content:
                logger.warning(f"No content extracted from {url}")
                return
            
            # Assess content quality
            is_rich, relevance_score = self.is_content_rich(content=content, title=title, url=url)
            body_is_rich, body_rel_score = self.is_content_rich(content=body_content, title=title, url=url)
            
            page_data =None
            if is_rich:
                # Extract keywords using spaCy
                keywords = self.extract_keywords(content) if self.nlp else []
                
                # Create summary
                summary = self.create_summary(content) if self.nlp else "Content extracted from mental health resource."
                
                if not body_is_rich:
                    page_data = {
                        "url": url,
                        "title": title or "No title",
                        "content": content,
                        "body_content": None,
                        "category": "general_mental_health",
                        "relevance_score": relevance_score,
                        "extracted_at": datetime.now().isoformat(),
                        "keywords": keywords,
                        "summary": summary
                    }
                else:
                    body_keywords = self.extract_keywords(body_content) if self.nlp else []
                    body_summary = self.create_summary(body_content) if self.nlp else "Body content extracted from mental health resource"
                    page_data = {
                        "url": url,
                        "title": title or "No title",
                        "content": content,
                        "body_content": body_content,
                        "category": "general_mental_health",
                        "relevance_score": max(body_rel_score , relevance_score),
                        "extracted_at": datetime.now().isoformat(),
                        "keywords": keywords,
                        "body_keywords": body_keywords,
                        "body_summary": body_summary,
                        "summary": summary
                    }
                
                self.data.append(page_data)
                if self.saving:
                   self.save_data()
                logger.info(f"✅ 🌟 CONTENT-RICH Saved mental health data: {url} (Score: {relevance_score:.2f}, Length: {len(content)})")
                self.content_rich_found += 1
            
            # Extract and queue new links for deeper crawling
            if depth < 5:
                links = self.extract_links(soup, url, depth)
                for link_info in links[:20]:  # Limit links per page
                    if link_info['is_priority']:
                        self.priority_queue.append((link_info['url'], link_info['depth']))
                    else:
                        self.regular_queue.append((link_info['url'], link_info['depth']))
            
            
            return self.data
                      
        except Exception as e:
            logger.error(f"Error processing {url}: {e}")

    def extract_keywords(self, text):
        """Extract keywords using spaCy NLP"""
        if not self.nlp:
            return []
            
        try:
            # Process text with spaCy
            doc = self.nlp(text[:1000000])  # Limit text length for processing
            
            keywords = []
            
            # Extract entities
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PERSON', 'GPE', 'PRODUCT'] and len(ent.text.strip()) > 2:
                    keywords.append(ent.text.strip().lower())
            
            # Extract noun phrases
            for chunk in doc.noun_chunks:
                if 2 <= len(chunk.text.split()) <= 4:
                    keywords.append(chunk.text.strip().lower())
            
            # Add mental health specific terms found in content
            text_lower = text.lower()
            for keyword in self.mental_health_keywords['primary']:
                if keyword in text_lower:
                    keywords.append(keyword)
            
            # Remove duplicates and return top keywords
            return list(dict.fromkeys(keywords))[:15]
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []

    def create_summary(self, text):
        """Create a summary of the content"""
        if not self.nlp:
            return text[:200] + "..." if len(text) > 200 else text
           
        try:
            sentences = text.split('.')[:5]  # First 5 sentences
            summary = '. '.join(s.strip() for s in sentences if len(s.strip()) > 10)
            return summary + "." if summary and not summary.endswith('.') else summary
        except:
            return text[:200] + "..." if len(text) > 200 else text

    def save_data(self):
        """Save extracted data to JSON file"""
        try:
            with open('new_health_data.json', 'a', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            logger.info("Data saved to new_health_data.json")
        except Exception as e:
            logger.error(f"Error saving data: {e}")

    async def crawl(self, start_urls, max_pages=100):
        """Enhanced crawling with depth control and dynamic content handling"""
        await self.initialize()
        
        # Add start URLs to priority queue
        for url in start_urls:
            self.priority_queue.append((url, 0))
        
        pages_processed = 0
        
        crawled_data = []
        try:
            while (self.priority_queue or self.regular_queue) and pages_processed < max_pages:
                # Process priority queue first
                if self.priority_queue:
                    url, depth = self.priority_queue.popleft()
                    queue_type = "PRIORITY"
                    logger.info(f"\n🌟 {queue_type} Processing: {url}")
                else:
                    url, depth = self.regular_queue.popleft()
                    queue_type = "REGULAR"
                    logger.info(f"\n📄 {queue_type} Processing: {url}")
                
                cr_data= await self.process_page(url, depth)
                crawled_data.append(item for sublist in cr_data for item in sublist)
                pages_processed += 1
                
                # Progress logging
                logger.info(f"Progress: {pages_processed}/{max_pages} pages processed, "
                          f"Priority queue: {len(self.priority_queue)}, "
                          f"Regular queue: {len(self.regular_queue)}, "
                          f"Content-rich found: {self.content_rich_found}")
                
                # Rate limiting
                await asyncio.sleep(random.uniform(1, 3))
            return crawled_data
                
        finally:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()

async def my_search_crawl(url, max_pgs=1, saving:bool=False):
    """function to run the enhanced crawler"""
    start_urls = []
    start_urls.append(url)
    
    crawler = EnhancedMentalHealthCrawler(saving=saving)
    crawled = await crawler.crawl(start_urls, max_pages=max_pgs)
    
    print(f"\n🎉 Crawling completed!")
    print(f"📊 Total content-rich pages found: {crawler.content_rich_found}")
    print(f"💾 Data saved to: new_health_data.json")
    
    return crawled

class Serper():
    def __init__(self, location:str="Kenya", autocorrect: bool=True, time_line:str = "qdr:m", page:int=1, language:str="en", country:str="Kenya", gl:str="ke"):
        self.url = "https://google.serper.dev/search"
        self.location = location if location.endswith(", Kenya") else f"{location}, {country}"
        self.autocorrect=autocorrect
        self.timeline=time_line
        self.page=page
        self.language=language
        self.gl=gl
        
        
    async def search(self, query):
        payload = json.dumps({
        "q": query,
        "location": self.location,
        "gl": self.gl,
        "hl": self.language,
        "autocorrect": False,
        "tbs": self.timeline,
        "page": self.page
        })
        headers = {
        'X-API-KEY': SERPER_KEY,
        'Content-Type': 'application/json'
        }

        response = requests.request("POST", self.url, headers=headers, data=payload)

        print(response.text)
        return response.text

class SearchContainer(BaseModel):
    position: Union[str, int]
    title: str
    snippet: str
    link: str
    
class ResContainer(BaseModel):
    source: str
    results: List[SearchContainer]
    
class CrawlHolder(BaseModel):
    url: str
    title: str
    snippet: str
    main_content: str
    ai_summary: str
    content_analysis: str
    extracted_at: str

async def ultimate_searcher(question, num_results=10):
    my_tavily = TavilyApiSearch()
    my_serp = SerpApiSearch(num_results=num_results)
    my_serper = Serper(time_line="qdr:y")
    
    search_results=[]
    
    async def search_thru_serp(question=question):
        try:
            serp_res = await my_serp.search_query(query=question)
            status = serp_res["search_metadata"]["status"]
            if  status.strip().lower()== "success" or serp_res:
                organic_res = serp_res["organic_results"]
                searched=[]
                for org_res in organic_res:
                    search_container= SearchContainer(
                    position= org_res["position"],
                    title= org_res["title"],
                    snippet= org_res["snippet"],
                    link= org_res["link"]
                    )
                    
                    searched.append(search_container)
                            
            res_container = ResContainer(
                source="serp_api",
                results= searched
            )
            
            return res_container
        except Exception as e:
            logger.info(f"Exception occurred calling serp_api search: {e}")
            return False
        
    async def search_thru_serper(question=question):
        try:
            serper_res = await my_serper.search(query=question)
            if serper_res:
                searched=[]
                organic_res = serper_res["organic"]
                for org_res in organic_res:
                    search_container= SearchContainer(
                    position= org_res["position"],
                    title= org_res["title"],
                    snippet= org_res["snippet"],
                    link= org_res["link"]
                    )

                    searched.append(search_container)
                    
                res_container = ResContainer(
                source="serp_api",
                results= searched
                )
                
                return res_container
        except Exception as e:
            logger.info(f"Exception occurred calling serper search: {e}")
            return False
        
    async def search_thru_tavily(question=question):
        try:
            tavily_res:Dict[Any, Any] = await my_tavily.search_tavily(query=question)
            searched=[]
            
            for i, datum in enumerate(tavily_res["results"]):
                search_container=SearchContainer(
                position=i + 1,
                title= datum["title"],
                snippet= datum["content"],
                link= datum["url"]
                )

                searched.append(search_container)
                
            res_container = ResContainer(
                source="serp_api",
                results= searched
            )
            
            return res_container
        except Exception as e:
            logger.info(f"Exception occurred calling tavily search: {e}")
            return False
    
    try:
        fetched_results = await search_thru_serp(question=question)
        return fetched_results
    except Exception as e:
        logger.error(f"error occurred using serp api, switching to tavily")
        fetched_results = await search_thru_tavily(question=question)
        return fetched_results
    except Exception as e:
        logger.error(f"error occurred using tavily, switching to serper")
        fetched_results = await search_thru_serper(question=question)
        return fetched_results
    except Exception as e:
        logger.error(f"The search failed while using search api's!")
        raise Exception("No search results found!")
    
async def web_search(query: str):
    try:
        final_res: ResContainer = await ultimate_searcher(question=query)
        api_source = final_res.source 
        best_result = final_res.results[0]
        second_result = final_res.results[1]
        best_snippet=f"{best_result.title} in detail, it talks about {best_result.snippet}"
        second_snippet=f"{second_result.title} in detail, it talks about {second_result.snippet}"

        first_link_crawl = await link_crawler(best_result.link, snippet=best_snippet)
        second_link_crawl = await link_crawler(second_result.link, snippet=second_snippet)
        
        logger.info(f"FIRST LINK RESULT: TYPE:{type(first_link_crawl)}")
        logger.info(f"SECOND LINK RESULT: TYPE:{type(second_link_crawl)}")
        
        best_final_crawl=None
        second_final_crawl=None
        try:
            best_final_crawl = CrawlHolder(
                url=first_link_crawl["url"],
                title=first_link_crawl["title"],
                snippet=best_snippet,
                main_content=first_link_crawl["main_content"],
                ai_summary=first_link_crawl["ai_enhancements"]["ai_summary"],
                content_analysis=first_link_crawl["ai_enhancements"]["content_analysis"],
                extracted_at=first_link_crawl["extracted_at"]
            )
            
            second_final_crawl = CrawlHolder(
                url=second_link_crawl["url"],
                title=second_link_crawl["title"],
                snippet=second_snippet,
                main_content=second_link_crawl["main_content"],
                ai_summary=second_link_crawl["ai_enhancements"]["ai_summary"],
                content_analysis=second_link_crawl["ai_enhancements"]["content_analysis"],
                extracted_at=second_link_crawl["extracted_at"]
            )
        except Exception as e:
           logger.error(f"Error occurred specifcally at converting into CrawlHolders, {e}")
        
        logger.info(f"Web search completed for the quesry: {query}, Working api was: {api_source}")
        best_output = await stringify_crawl_for_prompt(crawl_data=best_final_crawl)
        second_best_output = await stringify_crawl_for_prompt(crawl_data=second_final_crawl)
        
        return best_output, second_best_output
    
    except Exception as e:
        logger.warning(f"Error occurred at web_search: {e}, trying gemini...")
        try:
            gemini_search= AsyncGeminiClient()
            final_result = gemini_search.generate_content(prompt=query)
            return final_result
        except Exception as e:
            return qwen_instance.ask_Qwen(user_input=query)
        except Exception as e:
            raise Exception(f"Search failed on Gemini, error: {e}")





