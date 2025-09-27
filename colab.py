!pip install nlpaug

# =========================================
# ⚙️ CONFIG
# =========================================
training_arg = True  # Set to False for production mode

# =========================================
# 🧠 Imports
# =========================================
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments, AutoModelForCausalLM
from datasets import Dataset
from transformers import pipeline
import nlpaug.augmenter.word as naw
import random
import re
import torch
import os
import json
from google.colab import files
from google.colab import drive
import aiofiles
import logging
import nltk
nltk.download("averaged_perceptron_tagger", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)

import asyncio
from concurrent.futures import ProcessPoolExecutor

#Mount drive
drive.mount('/content/drive')

logging.basicConfig(level=logging.INFO, force=True)
logger = logging.getLogger(__name__)

base_file_path="/content/drive/MyDrive/Colab Notebooks"
data_source=f"{base_file_path}/encoded_intents.json"
extracted_data=[]
with open(data_source, "r", encoding="utf-8") as f:
    extracted_data=json.load(f)


# =========================================
# 📌 Intent Labels (Added "invalid")
# =========================================
INTENT_LABELS = {
    "mental wellbeing": 0,
    "nutrition": 1,
    "physical fitness": 2,
    "invalid": 3
}


def clean_overly_similar_samples(samples):
    seen = set()
    filtered = []

    for s in samples:
        # Normalize text: lowercase, strip punctuation/extra spaces
        norm_text = re.sub(r'[^\w\s]', '', s["text"].lower()).strip()

        # Skip if already seen
        if norm_text in seen:
            continue
        seen.add(norm_text)

        # (Optional) skip too short queries (like "hi", "ok")
        if len(norm_text.split()) < 3:
            continue

        filtered.append(s)

    return filtered

# Load T5 paraphraser (small but effective)
paraphraser = pipeline("text2text-generation", model="Vamsi/T5_Paraphrase_Paws")

# Synonym augmenter
syn_aug = naw.SynonymAug(aug_src='wordnet')

def augment_samples(samples, num_paraphrases=2, use_synonyms=True):
    augmented = []

    for s in samples:
        text, label = s["text"], s["label"]

        # Always keep original
        augmented.append({"text": text, "label": label})

        # Generate paraphrases
        try:
            outs = paraphraser(f"paraphrase: {text}",
                               num_return_sequences=num_paraphrases,
                                max_new_tokens=50,   # ✅ use this only
                                do_sample=True,
                                temperature=1.5,     # encourages diversity
                                top_p=0.9)
            for o in outs:
                aug_text = o['generated_text'].strip()
                if aug_text.lower() != text.lower():
                    augmented.append({"text": aug_text, "label": label})
        except Exception as e:
            print(f"Paraphrasing failed for: {text}, error: {e}")

        # Synonym augmentation (optional)
        if use_synonyms:
            try:
                syn_text = syn_aug.augment(text)
                if isinstance(syn_text, list):
                    syn_text = random.choice(syn_text)
                if syn_text.lower() != text.lower():
                    augmented.append({"text": syn_text, "label": label})
            except:
                pass

    return augmented

from collections import Counter
import random

def balance_classes(samples, target_size=None):
    """
    Oversamples intents so that all classes have the same size.
    If target_size is None, it uses the size of the largest class.
    """
    label_to_samples = {}
    for s in samples:
        label_to_samples.setdefault(s["label"], []).append(s)

    counts = Counter([s["label"] for s in samples])
    max_count = max(counts.values()) if target_size is None else target_size

    balanced = []
    for label, group in label_to_samples.items():
        if len(group) < max_count:
            # Oversample with replacement
            extra = random.choices(group, k=max_count - len(group))
            balanced.extend(group + extra)
        else:
            balanced.extend(group)

    random.shuffle(balanced)
    return balanced

def save_file(file_path, balanced_samp):
    with open(file_path, "a", encoding="utf-8")as f:
        f.write(balanced_samp)

def process_data(data):                                                                                                                                                                               
   
    data=data.copy()
    #clean dataset
    clean_samples = clean_overly_similar_samples(samples=data)
    # Then augment dataset
    augmented_samples = augment_samples(clean_samples, num_paraphrases=2, use_synonyms=True)
    balanced_samples = balance_classes(augmented_samples)
    
    print("="*80)
    print(f"Original size: {len(extracted_data)}")
    print(f"Cleaned samples size: {len(clean_samples)}")
    print(f"Augmented size: {len(augmented_samples)}")
    print(f"Balanced size: {len(balanced_samples)}")
    return balanced_samples

balanced_samples = process_data(data=extracted_data)  
balanced_file=f"{base_file_path}/balanced_intents.json"
logger.info("DOne, saving the file")
save_file(balanced_file, balanced_samples)




# =========================================
# 🧠 Load / Train Intent Classifier (TinyBERT)
# =========================================
tokenizer_cls = AutoTokenizer.from_pretrained("prajjwal1/bert-tiny")
model_cls_path = "./intent_classifier"
samples=balanced_samples

if training_arg or not os.path.exists(model_cls_path):
    print("🔄 Training intent classifier...")

    dataset = Dataset.from_list(samples)
    tokenized = dataset.map(lambda x: tokenizer_cls(x["text"], truncation=True, padding=True), batched=True)
    tokenized.set_format(type="torch", columns=["input_ids", "attention_mask"])
    # Corrected: Pass the list of labels directly
    tokenized = tokenized.add_column("labels", [s["label"] for s in samples])

    model_cls = AutoModelForSequenceClassification.from_pretrained("prajjwal1/bert-tiny", num_labels=len(INTENT_LABELS))

    training_args = TrainingArguments(
        output_dir=model_cls_path,
        per_device_train_batch_size=4,
        num_train_epochs=5,
        logging_dir="./logs",
        logging_steps=5,
        save_strategy="epoch"
    )

    trainer = Trainer(
        model=model_cls,
        args=training_args,
        train_dataset=tokenized
    )

    trainer.train()
    trainer.save_model(model_cls_path)
    tokenizer_cls.save_pretrained(model_cls_path)
else:
    print("📂 Loading saved intent classifier...")
    model_cls = AutoModelForSequenceClassification.from_pretrained(model_cls_path)
    tokenizer_cls = AutoTokenizer.from_pretrained(model_cls_path)

# =========================================
# 💬 Load DialogGPT-small for Conversational Response
# =========================================
chat_tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-small")
chat_model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-small")

chat_history_ids = None

def generate_dialog_response(user_input, history_ids=None):
    new_input_ids = chat_tokenizer.encode(user_input + chat_tokenizer.eos_token, return_tensors='pt')
    bot_input_ids = torch.cat([history_ids, new_input_ids], dim=-1) if history_ids is not None else new_input_ids
    chat_history = chat_model.generate(
        bot_input_ids,
        max_length=1000,
        pad_token_id=chat_tokenizer.eos_token_id
    )
    return chat_history, chat_tokenizer.decode(chat_history[:, bot_input_ids.shape[-1]:][0], skip_special_tokens=True)

# =========================================
# 🔍 Intent Classification Function
# =========================================
def classify_intent(text):
    inputs = tokenizer_cls(text, return_tensors="pt", truncation=True, padding=True)
    outputs = model_cls(**inputs)
    pred = torch.argmax(outputs.logits, dim=-1).item()
    for intent, label in INTENT_LABELS.items():
        if label == pred:
            return intent
    return "invalid"

# =========================================
# 🗣️ Chat Loop
# =========================================
feedback_data = []

print("\n🤖 Ready! Type 'exit' to quit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("👋 Goodbye!")
        break

    intent = classify_intent(user_input)

    if intent == "invalid" and not training_arg:
        print("🚫 Sorry, I can only help with mental wellbeing, nutrition, or physical fitness.")
    else:
        global chat_history_ids
        chat_history_ids, reply = generate_dialog_response(user_input, chat_history_ids)
        print(f"Bot ({intent}): {reply}")

    if training_arg:
        correct = input("Was the intent correct? (y/n): ")
        if correct.lower() == "n":
            new_intent = input("Enter correct intent (mental wellbeing/nutrition/physical fitness/invalid): ")
            if new_intent in INTENT_LABELS:
                feedback_data.append({"text": user_input, "label": INTENT_LABELS[new_intent]})

        if len(feedback_data) >= 5:
            print("🔁 Retraining with feedback...")
            samples.extend(feedback_data)
            dataset = Dataset.from_list(samples)
            tokenized = dataset.map(lambda x: tokenizer_cls(x["text"], truncation=True, padding=True), batched=True)
            tokenized.set_format(type="torch", columns=["input_ids", "attention_mask"])
            tokenized = tokenized.add_column("labels", [s["label"] for s in samples])
            trainer.train_dataset = tokenized
            trainer.train()
            trainer.save_model(model_cls_path)
            tokenizer_cls.save_pretrained(model_cls_path)
            feedback_data = []

# =========================================
# 💾 Save & Download Trained Classifier
# =========================================
print("💾 Saving model...")
model_cls.save_pretrained(model_cls_path)
tokenizer_cls.save_pretrained(model_cls_path)
files.download(model_cls_path + "/pytorch_model.bin")
files.download(model_cls_path + "/config.json")
files.download(model_cls_path + "/tokenizer.json")