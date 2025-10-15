import asyncio
import aiohttp
import json
import logging
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup
import spacy
from collections import deque
import random
from playwright.async_api import async_playwright
import re
import asyncio
import aiohttp
import json
import logging
import time
from datetime import datetime
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import spacy
import random
from playwright.async_api import async_playwright
from llm.call_ai import QWEN_LLM, SMOLL_LLM
import re
from typing import Dict, List, Optional, Tuple
import argparse
from pathlib import Path

# Enhanced logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnhancedMentalHealthCrawler:
    def __init__(self):
        self.nlp = None
        self.visited_urls = set()
        self.data = []
        self.priority_queue = deque()
        self.regular_queue = deque()
        self.content_rich_found = 0
        self.session = None
        self.playwright = None
        self.browser = None
        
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
                
                await self.process_page(url, depth)
                pages_processed += 1
                
                # Progress logging
                logger.info(f"Progress: {pages_processed}/{max_pages} pages processed, "
                          f"Priority queue: {len(self.priority_queue)}, "
                          f"Regular queue: {len(self.regular_queue)}, "
                          f"Content-rich found: {self.content_rich_found}")
                
                # Rate limiting
                await asyncio.sleep(random.uniform(1, 3))
                
        finally:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()

async def main_crawler():
    """Main function to run the enhanced crawler"""
    start_urls = [
        "https://www.nimh.nih.gov/",
        "https://www.mentalhealth.gov/",
        "https://www.healthline.com/health/mental-health",
        "https://www.healthline.com/reviews/mental-health-services-and-products",
        "https://www.healthline.com/sleep",
        "https://www.healthline.com/fitness",
        "https://www.healthline.com/nutrition",
        "https://www.apa.org/topics/mental-health",
        "https://www.mhanational.org/"
    ]
    
    crawler = EnhancedMentalHealthCrawler()
    await crawler.crawl(start_urls, max_pages=100)
    
    print(f"\n🎉 Crawling completed!")
    print(f"📊 Total content-rich pages found: {crawler.content_rich_found}")
    print(f"💾 Data saved to: new_health_data.json")

#Single link crawler with AI processing
class AIProcessor:
    """AI processing wrapper for local models"""
    
    def __init__(self):
        self.qwen = None
        self.llama = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize AI models"""
        try:
            self.qwen = SMOLL_LLM(temperature=0.5, num_predict=1000)
            self.llama = QWEN_LLM(temperature=0.3, num_predict=2000)
        except Exception as e:
            logger.warning(f"AI models not available: {e}")
    
    async def enhance_content_with_ai(self, content: str, title: str, url: str, snippet: str) -> Dict:
        """Enhance extracted content using AI models"""
        enhancements = {            
            "ai_summary": None,
            "content_analysis": None,
        }
        
        if not self.qwen and not self.llama:
            logger.info("AI models not available, skipping AI enhancement")
            return enhancements
        
        try:
             # Use Qwen for comprehensive analysis
            if self.qwen:
                analysis_prompt=""
                if not content:
                    analysis_prompt = f"Please get me more information on the subject in discussion within the Title: {title} and Snippet:{snippet} extracted from the Url:{url}"
                else:
                    analysis_prompt = f"""
                    Analyze this content and provide insights:
                    Title: {title}
                    URL: {url}
                    SNIPPET: {snippet}
                    Content: {content[:3000]}...
                    
                    Please provide:
                    1. Key insights or main points
                    2. Help get rid of any spammy or low-quality parts in health domain content especially things like advertisements, disclaimers, and promotional text.
                    """
                    
                qwen_response = await self.qwen.ask_Qwen(user_input=analysis_prompt)
                enhancements["content_analysis"] = qwen_response
            
            # Use Llama for summary and keywords
            if self.llama:
                summary_prompt=""
                if content:
                    summary_prompt = f"""
                        Summarize this content in a user-friendly way within a health domain context:
                        SNIPPET: {snippet}
                        CONTENT: {content[:2000]}
                        
                        Provide a clear, engaging summary that helps users understand the main points.
                    """ 
                else:
                     summary_prompt =f"""
                        Get me helpful information within a health domain on the subject in discussion within the
                        TITLE: {title}
                        and SNIPPET: {snippet} all extracted from the url: {url}
                        """
                
                
                llama_response = await self.llama.prompt_llama_stream(user_input=summary_prompt)
                enhancements["ai_summary"] = llama_response
            
            logger.info("AI content enhancement completed")
            
        except Exception as e:
            logger.error(f"AI processing error: {e}")
        
        return enhancements

class SingleURLContentExtractor:
    """Enhanced content extractor for single URLs with AI processing"""
    
    def __init__(self, use_ai: bool = False):
        self.nlp = None
        self.playwright = None
        self.browser = None
        self.use_ai = use_ai
        self.ai_processor = AIProcessor() if use_ai else None
        
        # Enhanced content keywords for better filtering
        self.content_keywords = {
            'quality_indicators': [
                'article', 'research', 'study', 'analysis', 'guide', 'tutorial',
                'review', 'overview', 'introduction', 'explanation', 'definition'
            ],
            'content_markers': [
                'content', 'information', 'details', 'description', 'summary',
                'background', 'methodology', 'results', 'conclusion', 'discussion'
            ]
        }
        
        # Content-rich selectors
        self.content_selectors = [
            'article', 'main', '[role="main"]', '.content', '.article-content',
            '.post-content', '.entry-content', '.page-content', '.article-body',
            '.text-content', 'section[class*="content"]', 'div[class*="article"]',
            '.post-body', '.entry-body', '.content-body', '.main-content'
        ]
        
        # Elements to remove for cleaner content
        self.remove_selectors = [
            'nav', 'footer', 'script', 'style', 'noscript', 'svg',
            'img[src^="data:"]', '[role="alert"]', '[role="banner"]',
            '[role="dialog"]', '[role="alertdialog"]', '[aria-modal="true"]',
            '.advertisement', '.ads', '.ad', '.promo', '.social-share',
            '.cookie-banner', '.newsletter-signup', '.sidebar', '.related-posts',
            '.comments', '.comment-section', '.social-media', '.share-buttons',
            'header', '.header', '.navigation', '.menu', '.breadcrumb'
        ]

    async def initialize(self):
        """Initialize spaCy model and browser"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("✅ spaCy model loaded successfully")
        except Exception as e:
            logger.warning(f"⚠️ Failed to load spaCy model: {e}")
            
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
                    '--disable-javascript-harmony-shipping',
                    '--disable-wake-on-wifi',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            logger.info("✅ Playwright browser initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Playwright: {e}")

    async def fetch_with_playwright(self, url: str, max_retries: int = 3) -> Tuple[Optional[str], Optional[str], Optional[int]]:
        """Enhanced page fetching with Playwright for dynamic content"""
        for attempt in range(max_retries):
            try:
                context = await self.browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                page = await context.new_page()
                
                # Block unnecessary resources to speed up loading
                await page.route("**/*.{png,jpg,jpeg,gif,webp,css,font,woff,woff2}", lambda route: route.abort())
                
                # Navigate to page with extended timeout
                response = await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                
                if response and response.status == 200:
                    # Wait for content to load
                    await page.wait_for_timeout(3000)
                    
                    # Try to expand collapsible content
                    try:
                        expandable_elements = await page.query_selector_all('[aria-expanded="false"]')
                        for element in expandable_elements[:10]:
                            await element.click()
                            await page.wait_for_timeout(500)
                    except:
                        pass
                    
                    # Try to click "Read More" or "Show More" buttons
                    try:
                        more_buttons = await page.query_selector_all('button:has-text("Read more"), button:has-text("Show more"), a:has-text("Read more")')
                        for button in more_buttons[:5]:
                            await button.click()
                            await page.wait_for_timeout(1000)
                    except:
                        pass
                    
                    # Wait for final content load
                    await page.wait_for_timeout(2000)
                    
                    # Get page content and metadata
                    content = await page.content()
                    title = await page.title()
                    
                    # Extract meta description
                    meta_description = await page.get_attribute('meta[name="description"]', 'content') or ""
                    
                    await context.close()
                    return content, title, response.status, meta_description
                    
                await context.close()
                
            except Exception as e:
                logger.warning(f"⚠️ Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    
        return None, None, None, None

    def extract_content_intelligently(self, soup: BeautifulSoup, url: str) -> Tuple[str, str, str]:
        """Enhanced content extraction using multiple strategies"""
        # Remove unwanted elements first
        for selector in self.remove_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        main_content = ""
        
        # Strategy 1: Look for main content areas
        for selector in self.content_selectors:
            content_elements = soup.select(selector)
            if content_elements:
                content_texts = []
                for element in content_elements:
                    text = element.get_text(strip=True, separator=' ')
                    if len(text) > 100:  # Only consider substantial content
                        content_texts.append(text)
                
                if content_texts:
                    # Take the longest content piece
                    main_content = max(content_texts, key=len)
                    break
        
        # Strategy 2: If no main content found, extract from paragraphs
        if not main_content or len(main_content) < 500:
            paragraphs = soup.find_all(['p', 'div', 'section'])
            content_parts = []
            
            for element in paragraphs:
                text = element.get_text(strip=True)
                # Filter substantial paragraphs
                if len(text) > 50 and not any(skip in text.lower() for skip in 
                                            ['cookie', 'subscribe', 'newsletter', 'advertisement']):
                    content_parts.append(text)
            
            if content_parts:
                main_content = ' '.join(content_parts)

        # Extract full body content for comparison
        body = soup.find('body')
        body_content = body.get_text(strip=True, separator=' ') if body else ""
        
        # Extract structured data
        structured_data = self.extract_structured_data(soup)
        
        # Clean up the text
        main_content = re.sub(r'\s+', ' ', main_content).strip()
        body_content = re.sub(r'\s+', ' ', body_content).strip()
        
        return main_content, body_content, structured_data

    def extract_structured_data(self, soup: BeautifulSoup) -> str:
        """Extract structured data like JSON-LD, Open Graph, etc."""
        structured_info = {}
        
        # Extract JSON-LD structured data
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict):
                    structured_info.update(data)
            except:
                pass
        
        # Extract Open Graph data
        og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
        for tag in og_tags:
            property_name = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if property_name and content:
                structured_info[f"og_{property_name}"] = content
        
        # Extract other meta tags
        meta_tags = soup.find_all('meta', attrs={'name': True})
        for tag in meta_tags:
            name = tag.get('name', '')
            content = tag.get('content', '')
            if name in ['description', 'keywords', 'author'] and content:
                structured_info[name] = content
        
        return json.dumps(structured_info, indent=2) if structured_info else ""

    def assess_content_quality(self, content: str, title: str, url: str) -> Tuple[bool, float, Dict]:
        """Comprehensive content quality assessment"""
        if not content or len(content) < 100:
            return False, 0.0, {}
            
        content_lower = content.lower()
        title_lower = title.lower() if title else ""
        
        quality_metrics = {
            'length_score': min(len(content) / 2000, 1.0),
            'structure_score': 0.0,
            'readability_score': 0.0,
            'information_density': 0.0
        }
        
        # Structure assessment
        sentences = content.split('.')
        paragraphs = content.split('\n\n')
        
        if len(sentences) > 5:
            quality_metrics['structure_score'] += 0.3
        if len(paragraphs) > 3:
            quality_metrics['structure_score'] += 0.2
            
        # Information density
        quality_keywords = self.content_keywords['quality_indicators'] + self.content_keywords['content_markers']
        keyword_matches = sum(1 for keyword in quality_keywords if keyword in content_lower)
        quality_metrics['information_density'] = min(keyword_matches / 20, 1.0)
        
        # Overall quality score
        total_score = sum(quality_metrics.values()) / len(quality_metrics)
        is_quality = total_score > 0.4 or len(content) > 1000
        
        return is_quality, total_score, quality_metrics

    def extract_keywords(self, text: str) -> List[str]:
        """Extract keywords using spaCy NLP"""
        if not self.nlp or not text:
            return []
            
        try:
            # Limit text length for processing
            doc = self.nlp(text[:500000])
            
            keywords = []
            
            # Extract named entities
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PERSON', 'GPE', 'PRODUCT', 'EVENT'] and len(ent.text.strip()) > 2:
                    keywords.append(ent.text.strip())
            
            # Extract noun phrases
            for chunk in doc.noun_chunks:
                if 2 <= len(chunk.text.split()) <= 4 and len(chunk.text.strip()) > 3:
                    keywords.append(chunk.text.strip())
            
            # Extract important single words
            important_pos = ['NOUN', 'PROPN', 'ADJ']
            for token in doc:
                if (token.pos_ in important_pos and 
                    len(token.text) > 3 and 
                    not token.is_stop and 
                    token.is_alpha):
                    keywords.append(token.text.lower())
            
            # Remove duplicates and return top keywords
            unique_keywords = list(dict.fromkeys(keywords))
            return unique_keywords[:25]
            
        except Exception as e:
            logger.error(f"❌ Error extracting keywords: {e}")
            return []

    def create_summary(self, text: str, max_sentences: int = 3) -> str:
        """Create an intelligent summary of the content"""
        if not text:
            return ""
            
        try:
            sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 20]
            
            if len(sentences) <= max_sentences:
                return '. '.join(sentences) + "."
            
            # Score sentences based on position and keyword density
            sentence_scores = {}
            
            for i, sentence in enumerate(sentences[:10]):  # Consider first 10 sentences
                score = 0.0
                
                # Position bonus (earlier sentences often more important)
                position_bonus = max(0, 1 - (i * 0.1))
                score += position_bonus
                
                # Length bonus (not too short, not too long)
                length = len(sentence.split())
                if 10 <= length <= 30:
                    score += 0.5
                
                # Keyword presence
                important_words = ['important', 'key', 'main', 'primary', 'significant', 
                                 'essential', 'crucial', 'fundamental', 'critical']
                for word in important_words:
                    if word in sentence.lower():
                        score += 0.3
                        break
                
                sentence_scores[i] = score
            
            # Select top sentences
            top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:max_sentences]
            top_sentences.sort(key=lambda x: x[0])  # Sort by original order
            
            summary_sentences = [sentences[i] for i, _ in top_sentences]
            summary = '. '.join(summary_sentences)
            
            return summary + "." if summary and not summary.endswith('.') else summary
            
        except Exception as e:
            logger.error(f"❌ Error creating summary: {e}")
            return text[:300] + "..." if len(text) > 300 else text

    async def extract_single_url(self, url: str, snippet: str) -> Dict:
            """Extract comprehensive content from a single URL"""
            logger.info(f"🔍 Starting extraction for: {url}")
            
            await self.initialize()
            
            extraction_result=None
            try:
                # Fetch page content
                html_content, title, status_code, meta_description = await self.fetch_with_playwright(url)
                
                if not html_content:
                    return {"error": "Failed to fetch page content", "url": url}
                    
                if status_code != 200:
                    return {"error": f"HTTP {status_code}", "url": url, "status_code": status_code}
                
                # Parse HTML
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Extract content using intelligent methods
                main_content, body_content, structured_data = self.extract_content_intelligently(soup, url)
                
                if not main_content:
                    return {"error": "No content could be extracted", "url": url}
                
                # Assess content quality
                is_quality, quality_score, quality_metrics = self.assess_content_quality(
                    main_content, title, url
                )
                
                # Extract metadata
                keywords = self.extract_keywords(main_content) if self.nlp else []
                summary = self.create_summary(main_content) if main_content else ""
                
                # Parse domain info
                parsed_url = urlparse(url)
                domain_info = {
                    "domain": parsed_url.netloc,
                    "scheme": parsed_url.scheme,
                    "path": parsed_url.path
                }
                
                # Build extraction result
                extraction_result = {
                    "url": url,
                    "title": title or "No title available",
                    "meta_description": meta_description,
                    "main_content": main_content,
                    "content_length": len(main_content),
                    "quality_score": quality_score,
                    "quality_metrics": quality_metrics,
                    "is_quality_content": is_quality,
                    "keywords": keywords,
                    "summary": summary,
                    "structured_data": structured_data,
                    "domain_info": domain_info,
                    "extracted_at": datetime.now().strftime("%B %d, %Y, %I:%M %p"),
                }
                
                # AI Enhancement (if enabled)
                if self.use_ai and self.ai_processor:
                    logger.info("🤖 Enhancing content with AI...")
                    ai_enhancements = await self.ai_processor.enhance_content_with_ai(
                        content=main_content, title=title, url=url, snippet=snippet)
                    extraction_result["ai_enhancements"] = ai_enhancements
                
                logger.warn(f"Extraction r3esults: {extraction_result}")
                
                logger.info(f"✅ Successfully extracted content from: {url}")
                logger.info(f"📊 Content length: {len(main_content)} chars, Quality score: {quality_score:.2f}")
                
                logger.warn(f"Saving results for future use::::::::")
                directory_name = Path("CrawledFolder")
                filepath = f"{directory_name}/crawl_extract.json"
                self.save_extraction_result(result=extraction_result, filename = filepath)
                return extraction_result
                
            except Exception as e:
                logger.error(f"❌ Error extracting content from {url}: {e}")
                return {"error": str(e), "url": url}
            
            finally:
                # Cleanup
                if self.browser:
                    await self.browser.close()
                if self.playwright:
                    await self.playwright.stop()

    def save_extraction_result(self, result: Dict, filename):
        """Save extraction result to JSON file"""
        try:
            with open(filename, 'a', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            logger.info(f"💾 Results saved to: {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving results: {e}")

async def main_cli():
    """Main function to run the single URL extractor"""
    parser = argparse.ArgumentParser(description='Extract content from a single URL')
    parser.add_argument('url', help='URL to extract content from')
    parser.add_argument('--ai', action='store_true', help='Enable AI enhancement (requires local models)')
    
    args = parser.parse_args()
    
    # Create extractor instance
    extractor = SingleURLContentExtractor(use_ai=args.ai)
    
    # Extract content
    result = await extractor.extract_single_url(args.url)
    
    # Display results
    print("\n" + "="*60)
    print("🎯 EXTRACTION COMPLETE")
    print("="*60)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return
    
    print(f"📄 Title: {result['title']}")
    print(f"🌐 URL: {result['url']}")
    print(f"📏 Content Length: {result['content_length']} characters")
    print(f"⭐ Quality Score: {result['quality_score']:.2f}")
    print(f"🏷️ Keywords: {', '.join(result['keywords'][:10])}")
    print(f"📝 Summary: {result['summary'][:200]}...")
    
    if result.get('ai_enhancements'):
        print("🤖 AI enhancements included")
    
    print(f"💾 Full results saved to file")

async def link_crawler(link: str, snippet: Optional[str] = None):
    """Main function to run the single URL extractor"""

    extractor = SingleURLContentExtractor(use_ai=True)
    
    # Extract content
    result = await extractor.extract_single_url(url=link, snippet=snippet)

    if "error" in result or not result:
        print(f"❌ Error: {result['error']}")
        logger.info(f"result is empty, have a look: {result}")
        pass
    

    if result.get('ai_enhancements'):
        print("🤖 AI enhancements included")
    
    return result


