import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
import re
import difflib
from typing import Set

logging.basicConfig(level=logging.INFO, force=True)
logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Cleans a string by removing digits, reducing multiple spaces to a single
    space, and removing most punctuation except for a specific set.

    Args:
        text: The input string to be cleaned.

    Returns:
        The cleaned string.
    """
    # Define a set of punctuation to keep
    KEEP_PUNCTUATION: Set[str] = {
        '!', '?', '"', "'", ',', ':'
    }
    
    remove_pattern = re.compile(rf'[^\w\s{"".join(re.escape(p) for p in KEEP_PUNCTUATION)}]')

    text = re.sub(r'\d+', '', text)
    
    cleaned_text = re.sub(remove_pattern, '', text)
    
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    
    return cleaned_text.strip().lower()

def normalize_label(label: str) -> str:
    """Remove digits/punctuation, collapse spaces, lowercase & strip."""
    cleaned = re.sub(r'[^a-zA-Z\s]', '', label)       # keep letters & spaces
    cleaned = re.sub(r'\s+', ' ', cleaned)            # collapse multiple spaces
    return cleaned.lower().strip()

def find_closest_label(typo_label, INTENT_LABELS: dict):
    """
    Simple function to find the closest matching label for typos
    Uses difflib to find the best match from valid labels
    """
    
    valid_labels = list(INTENT_LABELS.keys())
    
    # Normalize input
    normalized_typo = normalize_label(typo_label)

    # Normalize valid labels once
    normalized_map = {normalize_label(lbl): lbl for lbl in valid_labels}

    # ✅ First: exact normalized match
    if normalized_typo in normalized_map:
        return normalized_map[normalized_typo]

    
    # Use difflib to find the closest match
    closest_match = difflib.get_close_matches(
        typo_label.lower().strip(), 
        [label.lower() for label in valid_labels], 
        n=1,           # Return only the best match
        cutoff=0.4     # Lower threshold to catch more typos
    )
    
    if closest_match:
        # Find the original case version of the match
        for original_label in valid_labels:
            if original_label.lower() == closest_match[0]:
                return original_label
    
    # If no match found, default to "invalid"
    return "invalid"

def decode_labels(samples, clean_text:bool=False):
  """It takes in the samples array in different labes formattings and tries to consistently use the numerical mapping thru label_map on them if not as wa expected"""
  print("encoding the formats into a single consistent one started")
  
  label_map = {
    0 : "mental wellbeing",
    1 : "nutrition",
    2 : "physical fitness",
    3 : "invalid"
  }
  
  for s in samples:
    text = s["text"]
    label = s["label"]
    
    # Convert string labels -> int IDs
    if not isinstance(label, str):
      label = label_map[label]
      if clean_text:
        samples[text] = clean_text(text)
      
      samples[text] = text
      samples["label"] = label

  return samples

def encode_labels(samples, clean_text:bool=False):
  """It takes in the samples array in different labes formattings and tries to consistently use the numerical mapping thru label_map on them if not as wa expected"""
  print("encoding the formats into a single consistent one started")
  
  label_map= {
    "mental wellbeing": 0,
    "nutrition": 1,
    "physical fitness": 2,
    "invalid": 3
  }
  
  for s in samples:
    text = s["text"]
    label = s["label"]
    
    # Convert string labels -> int IDs
    if isinstance(label, str):
      label = label_map[label]

      if clean_text:
        samples[text] = clean_text(text)
      
      samples[text] = text
      samples["label"] = label
    
    if clean_text:
      samples[text] = clean_text(text)


  return samples