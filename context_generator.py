from chromadb_config  import ChromaDB
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from rapidfuzz import fuzz
from collections import defaultdict
import asyncio

base_path = "C:\\Users\\hp\\OneDrive\\Desktop\\Pythonia\\model\\content\\drive\\MyDrive\\Colab Notebooks"

label_map = {
    0 : "mental wellbeing",
    1 : "nutrition",
    2 : "physical fitness",
    3 : "invalid"
  }


async def get_model_intent(text: str)->str:
    model_path = f"{base_path}\\intent_classifier"
    # load tokenizer and model
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path)

    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    outputs = model(**inputs)
    intent_coded = torch.argmax(outputs.logits, dim=-1).item()
    intent_label = label_map[intent_coded]
    
    return intent_label

async def ad_detector_model(text: str):
    detector_path = f"{base_path}\\best_ad_detector"
    tokenizer = AutoTokenizer.from_pretrained(detector_path)
    model = AutoModelForSequenceClassification.from_pretrained(detector_path)
    
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    outputs = model(**inputs)
    detected_ad_coded = torch.argmax(outputs.logits, dim=-1).item()
    print(f"Text(ad suspected) found to be: {detected_ad_coded}")
    labeller: list[str] = ["not advertisement", "advertisement"]
    label=labeller[detected_ad_coded]
    print(f"Label: {label}")
    return label
   
async def chroma_results(prompt:str):
    db = ChromaDB(saving_path="known_intents_chroma")

    results = db.search_chromadb(prompt)
    
    return results

# Keyword and phrase definitions
INTENT_KEYWORDS = {
    "physical_fitness": [
        "gym", "workout", "exercise", "training", "cardio", "lifting", "run", "jog", "yoga", "fitness", "pushups"
    ],
    "mental_wellbeing": [
        "stress", "anxiety", "mindfulness", "meditate", "therapy", "depression", "calm", "mental health", "relax", "breathe"
    ],
    "nutrition": [
        "diet", "calories", "protein", "vitamins", "meal", "nutrition", "carbs", "fat", "healthy eating", "macros", "fiber"
    ]
}

INTENT_PHRASES = {
    "physical_fitness": [
        "go to the gym", "do some cardio", "lift weights", "start working out", "get fit"
    ],
    "mental_wellbeing": [
        "feeling anxious", "need to relax", "struggling mentally", "clear my mind", "cope with stress"
    ],
    "nutrition": [
        "eat healthy", "track my calories", "high protein diet", "cut sugar", "plan my meals"
    ]
}


async def keyword_score(input_lower: str) -> dict:
    scores = defaultdict(float)
    for intent, keywords in INTENT_KEYWORDS.items():
        scores[intent] += sum(1 for kw in keywords if kw in input_lower)
    
    return scores

async def phrase_score(input_lower: str) -> dict:
    scores = defaultdict(float)
    for intent, phrases in INTENT_PHRASES.items():
        scores[intent] += sum(1 for phrase in phrases if phrase in input_lower)
    
    return scores

async def fuzzy_score(input_lower: str) -> dict:
    scores = defaultdict(float)
    for intent, keywords in INTENT_KEYWORDS.items():
        scores[intent] += sum(1 for kw in keywords if fuzz.partial_ratio(input_lower, kw) >= 80)
    
    return scores


# Main checker
async def hardcoded_intent_checker(user_input: str) -> str:
    input_lower = user_input.lower()

    # Run all scorers concurrently
    keyword_scores, phrase_scores, fuzzy_scores = await asyncio.gather(
        keyword_score(input_lower),
        phrase_score(input_lower),
        fuzzy_score(input_lower)
    )

    # Aggregate scores
    final_scores = defaultdict(float)
    for scores in [keyword_scores, phrase_scores, fuzzy_scores]:
        for intent, score in scores.items():
            final_scores[intent] += score

    # Final decision
    best_intent = max(final_scores, key=final_scores.get)
    final_result = best_intent if final_scores[best_intent] > 0 else "invalid"

    print(f"✅ Final intent: {final_result}")
    return final_result

    