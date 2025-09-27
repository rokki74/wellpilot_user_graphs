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

import nltk
nltk.download("averaged_perceptron_tagger", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)


# =========================================
# 📌 Intent Labels (Added "invalid")
# =========================================
INTENT_LABELS = {
    "mental wellbeing": 0,
    "nutrition": 1,
    "physical fitness": 2,
    "invalid": 3
}

#reshuffle the samples data into a consistent format i.e at the label
def encode_labels(samples, label_map):
  """It takes in the samples array in different labes formattings and tries to consistently use the numerical mapping thru label_map on them if not as wa expected"""
  encoded = []
  print("encoding the formats into a single consistent one started")
  for s in samples:
    text = s["text"]
    label = s["label"]

    # Convert string labels -> int IDs
    if isinstance(label, str):
      label = label_map[label]
      encoded.append({"text": text, "label": label})

  return encoded

# =========================================
# 📌 Training Dataset
# =========================================
samples = [
    # Valid intents
    {"text": "How can I reduce stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What foods help with weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "Best exercises for building muscle?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "Could you advise me on how to stay happy!", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "So is swimming good for muscles?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "I need to eat healthy", "label": INTENT_LABELS["nutrition"]},
    # Invalid samples
    {"text": "Who won the football match yesterday?", "label": INTENT_LABELS["invalid"]},
    {"text": "Tell me a joke", "label": INTENT_LABELS["invalid"]},
    {"text": "What's the weather today?", "label": INTENT_LABELS["invalid"]},
    {"text": "Could you advise me on how to stay happy!", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for managing anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Is meditation useful for mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I cope with loneliness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to improve my mood naturally?", "label": INTENT_LABELS["mental wellbeing"]},

    # Valid intents - NUTRITION
    {"text": "What foods help with weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "I need to eat healthy", "label": INTENT_LABELS["nutrition"]},
    {"text": "Are avocados good for you?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How much protein should I eat daily?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What should a vegan eat for calcium?", "label": INTENT_LABELS["nutrition"]},
    {"text": "Healthiest breakfast options?", "label": INTENT_LABELS["nutrition"]},

    # Valid intents - PHYSICAL FITNESS
    {"text": "Best exercises for building muscle?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "So is swimming good for muscles?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How many steps should I take each day?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "Workout routines for beginners?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "What is the best way to get fit fast?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "Benefits of strength training?", "label": INTENT_LABELS["physical fitness"]},

    # Invalid samples
    {"text": "Who won the football match yesterday?", "label": INTENT_LABELS["invalid"]},
    {"text": "Tell me a joke", "label": INTENT_LABELS["invalid"]},
    {"text": "What's the weather today?", "label": INTENT_LABELS["invalid"]},
    {"text": "Translate this sentence into French", "label": INTENT_LABELS["invalid"]},
    {"text": "Play my favorite song", "label": INTENT_LABELS["invalid"]},
    {"text": "Book a table at the restaurant", "label": INTENT_LABELS["invalid"]},
]

samples += [
  {
    "text": "how do i relieve stress",
    "label": "mental wellbeing"
  },
  {
    "text": "i need nice breakfast",
    "label": "nutrition"
  },
  {
    "text": "is running good?",
    "label": "physical fitness"
  },
  {
    "text": "how do i reduce fats",
    "label": "nutrition"
  },
  {
    "text": "i need a psychiatrists",
    "label": "mental wellbeing"
  },
  {
    "text": "y",
    "label": "mental wellbeing"
  },
  {
    "text": "how to eat healthy",
    "label": "nutrition"
  },
  {
    "text": "is there food that can help with my stomach lining?",
    "label": "nutrition"
  },
  {
    "text": "how do i prevent anxiety",
    "label": "mental wellbeing"
  },
  {
    "text": "could you advice me on how to stay happy!",
    "label": "mental wellbeing"
  },
  {
    "text": "how can i socialize with friends",
    "label": "mental wellbeing"
  },
  {
    "text": "is it scientifically true that i walking can help refresh our minds",
    "label": "mental wellbeing"
  },
  {
    "text": "so what is the best meal for lunch time",
    "label": "mental wellbeing"
  },
  {"text":"why is it that i often feel sad"
   "label": "memntal wellbeing"
  },
  {
    "text": "why is it that i often feel sad?",
    "label": "mental wellbeing"
  },
  {
    "text": "i feel sad",
    "label": "mental wellbeing"
  },
  {
    "text": "i am happy",
    "label": "mental wellbeing"
  },
  {
    "text": "i am hungry",
    "label": "nutrition"
  },
  {
    "text": "i need to eat healthy",
    "label": "nutrition"
  },
  {
    "text": "why do people become sad",
    "label": "mental wellbeing"
  },
  {
    "text": "have you eaten?",
    "label": "nutrition"
  },
  {
    "text": "why? you need to eat",
    "label": "nutrition"
  },
  {
    "text": "so is swimming good for muscles?",
    "label": "physical fitness"
  },
  {
    "text": "now we are out of time, im am so stressed",
    "label": "mental wellbeing"
  },
  {
    "text": "i am stressed",
    "label": "mental wellbeing"
  },
  {
    "text": "i need to go for hiking",
    "label": "physical fitness"
  },
  {
    "text": "are you sad",
    "label": "mental wellbeing"
  },
  {
    "text": "are you happy",
    "label": "mental wellbeing"
  }
]

samples += [

    {"text": "How can I stop overthinking every night?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Ways to relax before going to sleep?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stay positive when everything feels hard?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are some simple habits to boost my mood?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Can meditation help me manage stress at work?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to cope with loneliness when living alone?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best daily routines for better mental health?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I handle panic attacks naturally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Tips for building confidence and self-esteem?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What can I do to prevent burnout at work?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stay calm before an important presentation?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What hobbies are good for reducing anxiety?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I improve focus when my mind feels cloudy?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are grounding techniques for stress relief?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I deal with constant worrying?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best way to start journaling for mental health?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop comparing myself to others?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What affirmations actually work for happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I feel more motivated every morning?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Ways to cope with grief after losing someone?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I practice mindfulness daily?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are some breathing exercises for relaxation?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I become more emotionally resilient?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What strategies help reduce social anxiety?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I feel happier with small daily habits?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best podcasts for improving mental wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I detach from negative thoughts?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are tips for staying hopeful during tough times?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to avoid feeling overwhelmed by small tasks?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can gratitude journals make me happier?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best self-care practices for weekends?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stop procrastinating when anxious?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Can yoga help improve my mood?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to create a calming bedtime routine?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What music is best for relaxation?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to avoid emotional exhaustion?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are quick stress relief methods at work?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I feel more connected with others?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I balance my emotions better?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I stop feeling so restless?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What daily practices help reduce anxiety long term?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I overcome fear of failure?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I increase patience in daily life?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to feel more peaceful in the mornings?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What small steps help me avoid negativity?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I boost my self-worth naturally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the best way to let go of past mistakes?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to develop more compassion for myself?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to regain motivation after feeling down?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are calming bedtime rituals for better sleep?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop being so hard on myself?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What small acts of kindness can I do daily?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I reduce racing thoughts at night?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best morning habits to set a positive tone?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I become more grateful?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Can spending time in nature improve mood?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop dwelling on the past?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "Best way to reset after a stressful week?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stay emotionally stable during conflicts?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I forgive myself for mistakes?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What rituals help reduce anxiety in the morning?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop taking things personally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can laughter improve mental health?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does gratitude play in happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I set healthier boundaries with people?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are quick relaxation techniques?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can deep breathing calm my mind?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I control anger more effectively?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can volunteering boost mental wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the role of kindness in happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I live more mindfully?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop worrying about the future?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the best way to create a gratitude habit?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I reduce stress during exams?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I feel more hopeful when life is tough?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What techniques help with emotional regulation?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stop self-doubt from controlling me?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I recharge after social events?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to build resilience in stressful jobs?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does journaling play in healing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to manage emotions during arguments?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I stop replaying conversations in my head?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are best books for improving positivity?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I train my brain to think positively?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I deal with constant mental fatigue?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are good relaxation practices for evenings?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I build a consistent meditation habit?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does gratitude play in healing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop perfectionism from stressing me?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the link between optimism and health?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I improve my emotional awareness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stay calm in unpredictable situations?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to reset my mood when I feel low?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What apps are good for mental wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to create a stress-free morning routine?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What practices help with self-acceptance?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I avoid negative influences?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stay mentally strong under pressure?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are the benefits of gratitude journals?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I improve self-compassion daily?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I overcome feelings of worthlessness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I detach from toxic people?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the best way to quiet a busy mind?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stay hopeful during recovery?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I build optimism step by step?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are calming hobbies for anxiety?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I shift my focus away from stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the role of nature in reducing stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I manage fear during uncertainty?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can gratitude meditation improve happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are some fun activities that reduce stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I reframe negative experiences?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I accept things I cannot control?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are effective strategies to stop worrying?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to bring more joy into my day?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can gratitude transform my mindset?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stay calm when plans change?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the impact of smiling on wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I simplify my life to reduce stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to regain positivity after setbacks?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does creativity play in healing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I stop guilt from overwhelming me?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I calm myself before bed?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to prevent emotional burnout?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are habits of mentally strong people?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can kindness improve mental wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What strategies help with mental clarity?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to create a relaxing space at home?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I deal with rejection better?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are small wins to celebrate daily?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to find calm during uncertainty?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I feel lighter emotionally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the best way to manage daily stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stop worrying about things I can’t change?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I enjoy the present more?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are positive rituals for mornings?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to avoid burnout while studying?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the link between kindness and joy?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I relax my mind quickly?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I reduce exam stress naturally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are mindful eating habits?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to boost positivity through gratitude?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role do friends play in wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I feel more balanced emotionally?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to manage overthinking at work?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What practices help reduce daily worries?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I train my brain to relax?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I make time for self-care?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the power of smiling daily?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I be kinder to myself?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I stop worrying at bedtime?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What daily gratitude rituals work best?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to overcome constant stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What hobbies bring joy and peace?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to reset my emotions after stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are practical steps for calmness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I manage emotions better?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I avoid spiraling thoughts?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the best way to cultivate gratitude?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to find joy in little things?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I keep stress under control?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the role of breathing in relaxation?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stay motivated while struggling?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are calming morning rituals?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to regain balance after stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can kindness reduce negativity?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What strategies bring emotional peace?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I calm down quickly in public?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What are short practices for mental clarity?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to let go of unnecessary worries?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I feel mentally lighter?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the benefit of positive affirmations?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I handle stress without breaking down?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the fastest way to relax?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to build optimism in daily life?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I reduce mental clutter?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I avoid stress eating?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the role of rest in mental wellbeing?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I reset my brain for calmness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does nature play in happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I avoid negativity from social media?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What is the best way to restore inner peace?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to reduce overthinking during exams?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can mindfulness improve happiness?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What’s the role of humor in reducing stress?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How to stay present and mindful?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How do I calm myself during panic?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "What role does gratitude play in daily joy?", "label" : INTENT_LABELS["mental wellbeing"]},

    {"text": "How can I feel more hopeful?", "label" : INTENT_LABELS["mental wellbeing"]},
]

samples += [
    # Physical fitness samples
    {"text": "what are the best exercises for building muscle?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How often should I do cardio to stay healthy?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "Tips for improving endurance during workouts?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How can I prevent injuries while exercising?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "What is a good warm-up routine before lifting weights?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How do I increase my flexibility?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "Best exercises for weight loss?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How long should my workout sessions be?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "What are effective strength training methods?", "label": INTENT_LABELS["physical fitness"]},
    {"text": "How to improve muscle recovery after exercise?", "label": INTENT_LABELS["physical fitness"]},
    # ... (Add 240 more physical fitness related samples in the same style) {"text": "Wha

    # Nutrition samples
    {"text": "What are the best foods for weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How much protein do I need daily?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are healthy snack options?", "label": INTENT_LABELS["nutrition"]},
    {"text": "Can I gain muscle without supplements?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to read nutrition labels effectively?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What vitamins are essential for overall health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to balance carbs and fats in my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are signs of dehydration?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to plan meals for better nutrition?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are good sources of plant-based protein?", "label": INTENT_LABELS["nutrition"]},
    # ... (Add 240 more nutrition related samples in the same style)
]

samples += [

    {"text": "How to stay motivated for regular workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are low-impact exercises for beginners?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to improve cardiovascular health?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the best way to burn belly fat?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I build leg strength effectively?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What equipment do I need for home workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can I gain muscle with bodyweight exercises?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I do a proper push-up?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the difference between aerobic and anaerobic exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How much water should I drink during workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the role of protein in muscle building?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Is it better to work out in the morning or evening?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I increase my stamina for running?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are circuit training workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to reduce muscle soreness after exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the best way to incorporate stretching?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I improve balance through exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is cross-training and why is it beneficial?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to track calories burned during exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can exercise help with chronic pain?", "label": INTENT_LABELS["physical fitness"]},

]

samples += [

    {"text": "What are the best foods for weight loss?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How much protein do I need daily?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are healthy snack options?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Can I gain muscle without supplements?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to read nutrition labels effectively?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What vitamins are essential for overall health?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to balance carbs and fats in my diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are signs of dehydration?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to plan meals for better nutrition?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are good sources of plant-based protein?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to reduce sugar intake?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are the benefits of eating whole foods?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How important is fiber in the diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How do I know if I’m allergic to certain foods?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What is intermittent fasting and is it safe?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to increase my daily water intake?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What supplements should I consider?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to avoid overeating?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are the effects of caffeine on health?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Best foods for improving digestion?", "label": INTENT_LABELS["nutrition"]},

]

samples += [

    {"text": "What exercises help tone the arms?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to start running as a beginner?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is HIIT and is it effective?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I measure my fitness progress?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can I build muscle without weights?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to improve posture through exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are the benefits of yoga for fitness?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to avoid plateauing in workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Best stretches before and after exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How many rest days do I need per week?", "label": INTENT_LABELS["physical fitness"]},



    {"text": "How to stay motivated for regular workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are low-impact exercises for beginners?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to improve cardiovascular health?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the best way to burn belly fat?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I build leg strength effectively?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What equipment do I need for home workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can I gain muscle with bodyweight exercises?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I do a proper push-up?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the difference between aerobic and anaerobic exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How much water should I drink during workouts?", "label": INTENT_LABELS["physical fitness"]},

]

samples += [

    {"text": "What’s the role of protein in muscle building?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Is it better to work out in the morning or evening?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I increase my stamina for running?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are circuit training workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to reduce muscle soreness after exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the best way to incorporate stretching?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I improve balance through exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is cross-training and why is it beneficial?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to track calories burned during exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can exercise help with chronic pain?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s a good beginner workout plan?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Should I work out every day?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to maintain fitness while traveling?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Are fitness apps useful for tracking progress?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I strengthen my core muscles?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What home exercises can replace gym equipment?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I set fitness goals I can achieve?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the impact of rest on muscle growth?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Does walking daily improve cardiovascular health?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I safely return to exercise after an injury?", "label": INTENT_LABELS["physical fitness"]},

]

samples += [

    {"text": "How to create a balanced vegetarian diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What foods help improve brain function?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How much fat should I eat daily?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What foods can boost my immune system?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are carbs bad for weight loss?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I reduce salt intake?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are probiotics and their benefits?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I eat healthy on a budget?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What is the role of antioxidants in health?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to manage sugar cravings?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What is the glycemic index and why does it matter?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I increase my intake of vitamins naturally?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What foods should I avoid for better skin?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Why is meal prepping important?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How do I balance nutrition and exercise?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Can I eat carbs at night?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How does hydration affect metabolism?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are good sources of omega-3 fatty acids?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to understand food portion sizes?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are supplements necessary for athletes?", "label": INTENT_LABELS["nutrition"]},

]

samples += [

    {"text": "How do processed foods affect my health?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are smoothies a healthy breakfast option?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What does 'clean eating' mean?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I spot hidden sugars in foods?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What is the best way to get enough calcium?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are superfoods and do they work?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to safely lose weight through diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What foods should I eat for healthy hair?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are energy drinks safe?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I keep my cholesterol in check?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What drinks help with hydration besides water?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Do I need vitamin D supplements?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I make healthy choices when dining out?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are low-fat foods always healthier?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What is mindful eating and its benefits?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How do food allergies differ from intolerances?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to avoid nutrient deficiencies on a vegan diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are signs of food intolerance?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to get more iron from food?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are natural sweeteners better than sugar?", "label": INTENT_LABELS["nutrition"]},

]

samples += [

    {"text": "How to choose healthy options in the grocery store?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Can multivitamins replace a balanced diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What impact does skipping meals have?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Do I need protein shakes if I work out?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I cut down on processed snacks?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What does organic food mean?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Are low-carb diets safe?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What’s the healthiest way to cook vegetables?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are the benefits of eating locally grown food?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Should I avoid gluten if I’m not allergic?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How does alcohol affect nutrition?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Can I trust diet trends on social media?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How do legumes fit in a healthy diet?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How often should I eat seafood?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Can lack of sleep affect nutrition?", "label": INTENT_LABELS["nutrition"]},

    {"text": "What are the dangers of fad diets?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How to make healthier desserts?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Is fruit juice as healthy as whole fruit?", "label": INTENT_LABELS["nutrition"]},

    {"text": "How can I meal prep for a busy week?", "label": INTENT_LABELS["nutrition"]},

    {"text": "Does vitamin C prevent colds?", "label": INTENT_LABELS["nutrition"]},

]

samples += [

    {"text": "How can stretching improve mobility?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is functional training?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Are resistance bands effective for strength?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are bodyweight exercises for beginners?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to stay active at a desk job?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the best warm up before running?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How does regular exercise affect sleep?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is a healthy heart rate during exercise?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can exercise help manage chronic conditions?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do I measure my flexibility progress?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is the difference between Pilates and yoga?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can I make morning workouts a habit?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is circuit training for fat loss?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How long should rest intervals be in lifting?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s the safest way to increase running distance?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can kids do strength training safely?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to stick to a workout routine long-term?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What exercise helps with lower back pain?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to avoid shin splints when running?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Should I exercise if I feel tired?", "label": INTENT_LABELS["physical fitness"]},

]

samples += [

    {"text": "What should I do on rest days?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to make exercise more enjoyable?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are good exercises for seniors?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What music helps motivate during workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to maintain good form during deadlifts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can group fitness classes boost motivation?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are proper breathing techniques for running?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to make time for fitness with a busy schedule?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How do plyometric exercises improve power?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Is fitness tracking technology accurate?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What’s a good cool-down after intense workouts?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to vary workouts to avoid boredom?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What is the best way to train for a marathon?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can exercise help with stress relief?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Can gardening count as physical activity?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are signs of overtraining?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How to safely lift heavy weights?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "How can dance workouts benefit health?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "Is swimming good for overall fitness?", "label": INTENT_LABELS["physical fitness"]},

    {"text": "What are active recovery exercises?", "label": INTENT_LABELS["physical fitness"]},

]

samples += [
    {"text": "What are the best foods for weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How much protein do I need daily?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are healthy snack options?", "label": INTENT_LABELS["nutrition"]},
    {"text": "Can I gain muscle without supplements?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to read nutrition labels effectively?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What's a balanced diet for a vegetarian?", "label": INTENT_LABELS["nutrition"]},
    {"text": "Tips for meal prepping for the week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to curb sugar cravings?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of drinking more water?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthier on a budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some high-fiber foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy breakfast in a hurry?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What foods help with bloating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to create a meal plan for weight gain?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What is the difference between good and bad fats?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat more vegetables without noticing?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to junk food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How much water should I drink per day?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that boost metabolism?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy while traveling?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of a plant-based diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce my calorie intake?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dessert ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough iron as a vegan?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the best foods to eat before a workout?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a quick and healthy dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What's a good low-carb meal plan?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy at a fast-food restaurant?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some protein sources for non-meat eaters?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to calculate my daily calorie needs?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy smoothie recipes?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to increase my fruit and vegetable intake?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve skin health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to stop emotional eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What's the best way to get enough vitamins?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to choose healthy cooking oils?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to soda?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I reduce my sugar intake?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What foods help me stay full longer?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to meal prep for a whole family?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy lunch ideas for work?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein from plants?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some easy, healthy dinner recipes?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to stay on track with my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the best foods for post-workout recovery?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough calcium without dairy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some gluten-free meal ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I improve my gut health with food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of healthy fats?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy weeknight dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some high-protein breakfast ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat more mindfully?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What's a good diet for muscle building?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce my sodium intake?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that boost my energy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy at a restaurant?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of probiotics?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to plan a healthy shopping list?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy freezer meals?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy on the go?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve focus and memory?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to meal prep for a single person?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to rice?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat less meat?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What's the best way to get enough protein for workouts?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I increase my fiber intake?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for snacking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy without cooking every night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some ways to make vegetables taste better?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to find a healthy balance in my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some low-calorie snack ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're busy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy tips for a sweet tooth?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce cravings for unhealthy foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy breakfast ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy relationship with food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy comfort foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into a vegetarian diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I improve my diet for better sleep?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a college student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy lunch ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to stay full throughout the day?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy substitutions for baking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I get more nutrients from my meals?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help reduce inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy with a busy work schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy meal ideas for picky eaters?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to track my macros correctly?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy ways to gain weight?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my own healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of a low-sugar diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you don't like cooking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to pasta?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to find motivation to eat healthy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for glowing skin?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my food healthier without sacrificing taste?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve brain health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and stay on a budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast options for kids?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I stop binge eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with anxiety?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to increase my protein intake for muscle growth?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to junk food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to read food labels for sugar content?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snacks for a road trip?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a quick and healthy smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that boost the immune system?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and still enjoy food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dinner ideas for families?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce bloating with diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods for a healthy gut?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy while dining out?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to chips?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for weight management?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with a cold?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a tight schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy desserts at home?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve heart health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce my intake of processed foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for fast food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my meals more nutrient-dense?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with energy levels?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're not a good cook?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugary drinks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat for a flat stomach?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more fiber in my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snack ideas for late at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to manage a healthy diet for a family?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to choose healthy food options at the grocery store?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy lunch ideas to pack?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein without meat?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast ideas for weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy meals from scratch?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve mood?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dessert ideas that aren't too sweet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy and save money?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods to avoid for a healthy diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to meal prep for a week of healthy eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more vitamins from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy dinner recipes?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy during the holidays?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to coffee?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy salad dressing?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with brain fog?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're a vegetarian?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for snacks on the go?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a balanced diet for a healthy lifestyle?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for a healthy heart?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein for workouts?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugar?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy breakfast smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with muscle soreness?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a meal plan that works for me?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to white bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough energy from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for strong bones?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a budget and stay on track?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for a quick dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy relationship with food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy comfort foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into a vegetarian diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I improve my diet for better sleep?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a college student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy lunch ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to stay full throughout the day?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy substitutions for baking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I get more nutrients from my meals?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help reduce inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy with a busy work schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy meal ideas for picky eaters?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to track my macros correctly?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy ways to gain weight?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my own healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of a low-sugar diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you don't like cooking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to pasta?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to find motivation to eat healthy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for glowing skin?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my food healthier without sacrificing taste?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve brain health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and stay on a budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast options for kids?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I stop binge eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with anxiety?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to increase my protein intake for muscle growth?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to junk food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to read food labels for sugar content?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snacks for a road trip?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a quick and healthy smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that boost the immune system?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and still enjoy food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dinner ideas for families?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce bloating with diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods for a healthy gut?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy while dining out?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to chips?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for weight management?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with a cold?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a tight schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy desserts at home?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve heart health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce my intake of processed foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for fast food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my meals more nutrient-dense?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with energy levels?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're not a good cook?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugary drinks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat for a flat stomach?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more fiber in my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snack ideas for late at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to manage a healthy diet for a family?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to choose healthy food options at the grocery store?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy lunch ideas to pack?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein without meat?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast ideas for weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy meals from scratch?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve mood?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dessert ideas that aren't too sweet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy and save money?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods to avoid for a healthy diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to meal prep for a week of healthy eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more vitamins from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy dinner recipes?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy during the holidays?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to coffee?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy salad dressing?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with brain fog?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're a vegetarian?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for snacks on the go?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a balanced diet for a healthy lifestyle?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for a healthy heart?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein for workouts?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugar?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy breakfast smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with muscle soreness?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a meal plan that works for me?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to white bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough energy from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for strong bones?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a budget and stay on track?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for a quick dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy relationship with food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy comfort foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into a vegetarian diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I improve my diet for better sleep?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a college student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy lunch ideas?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to stay full throughout the day?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy substitutions for baking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I get more nutrients from my meals?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help reduce inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy with a busy work schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy meal ideas for picky eaters?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to track my macros correctly?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy ways to gain weight?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my own healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are the benefits of a low-sugar diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you don't like cooking?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to pasta?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to find motivation to eat healthy?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for glowing skin?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my food healthier without sacrificing taste?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve brain health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and stay on a budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast options for kids?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I stop binge eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with anxiety?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to increase my protein intake for muscle growth?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to junk food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to read food labels for sugar content?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snacks for a road trip?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a quick and healthy smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that boost the immune system?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy and still enjoy food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dinner ideas for families?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce bloating with diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods for a healthy gut?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy while dining out?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to chips?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a healthy meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for weight management?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more protein into my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with a cold?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a tight schedule?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy snacks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy desserts at home?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve heart health?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to reduce my intake of processed foods?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for fast food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I make my meals more nutrient-dense?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with energy levels?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're not a good cook?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugary drinks?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a meal plan for a week?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods to eat for a flat stomach?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more fiber in my diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy snack ideas for late at night?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to manage a healthy diet for a family?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with inflammation?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to choose healthy food options at the grocery store?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy lunch ideas to pack?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein without meat?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy breakfast ideas for weight loss?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make healthy meals from scratch?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that improve mood?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a student budget?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy dessert ideas that aren't too sweet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How can I eat healthy and save money?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods to avoid for a healthy diet?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to meal prep for a week of healthy eating?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for dinner?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get more vitamins from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some quick and healthy dinner recipes?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy during the holidays?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to coffee?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy salad dressing?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with brain fog?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy when you're a vegetarian?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for snacks on the go?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to build a balanced diet for a healthy lifestyle?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for a healthy heart?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough protein for workouts?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to sugar?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a healthy breakfast smoothie?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some foods that help with muscle soreness?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to make a meal plan that works for me?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy alternatives to white bread?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to get enough energy from my food?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy foods for strong bones?", "label": INTENT_LABELS["nutrition"]},
    {"text": "How to eat healthy on a budget and stay on track?", "label": INTENT_LABELS["nutrition"]},
    {"text": "What are some healthy options for a quick dinner?", "label": INTENT_LABELS["nutrition"]},
]

samples += [
    {"text": "How can I stop overthinking every night?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Ways to relax before going to sleep?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stay positive when everything feels hard?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some simple habits to boost my mood?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Can meditation help me manage stress at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to cope with loneliness when living alone?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best daily routines for better mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I handle panic attacks naturally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Tips for building confidence and self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What can I do to prevent burnout at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay calm before an important presentation?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What hobbies are good for reducing anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I improve focus when my mind feels cloudy?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are grounding techniques for stress relief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I deal with constant worrying?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best way to start journaling for mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop comparing myself to others?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What affirmations actually work for happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel more motivated every morning?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Ways to cope with grief after losing someone?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I practice mindfulness daily?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some breathing exercises for relaxation?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I become more emotionally resilient?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What strategies help reduce social anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel happier with small daily habits?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best podcasts for improving mental wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I detach from negative thoughts?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are tips for staying hopeful during tough times?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to avoid feeling overwhelmed by small tasks?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can gratitude journals make me happier?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best self-care practices for weekends?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop procrastinating when anxious?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Can yoga help improve my mood?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to create a calming bedtime routine?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What music is best for relaxation?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to avoid emotional exhaustion?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are quick stress relief methods at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel more connected with others?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I balance my emotions better?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I stop feeling so restless?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What daily practices help reduce anxiety long term?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I overcome fear of failure?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I increase patience in daily life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more peaceful in the mornings?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What small steps help me avoid negativity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I boost my self-worth naturally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the best way to let go of past mistakes?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to develop more compassion for myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to regain motivation after feeling down?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are calming bedtime rituals for better sleep?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop being so hard on myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What small acts of kindness can I do daily?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I reduce racing thoughts at night?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best morning habits to set a positive tone?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I become more grateful?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Can spending time in nature improve mood?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop dwelling on the past?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "Best way to reset after a stressful week?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stay emotionally stable during conflicts?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I forgive myself for mistakes?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What rituals help reduce anxiety in the morning?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop taking things personally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can laughter improve mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does gratitude play in happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I set healthier boundaries with people?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are quick relaxation techniques?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can deep breathing calm my mind?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I control anger more effectively?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can volunteering boost mental wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the role of kindness in happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I live more mindfully?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop worrying about the future?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the best way to create a gratitude habit?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I reduce stress during exams?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I feel more hopeful when life is tough?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What techniques help with emotional regulation?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop self-doubt from controlling me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I recharge after social events?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to build resilience in stressful jobs?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does journaling play in healing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage emotions during arguments?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I stop replaying conversations in my head?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are best books for improving positivity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I train my brain to think positively?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I deal with constant mental fatigue?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are good relaxation practices for evenings?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I build a consistent meditation habit?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does gratitude play in healing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop perfectionism from stressing me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the link between optimism and health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I improve my emotional awareness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stay calm in unpredictable situations?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to reset my mood when I feel low?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What apps are good for mental wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to create a stress-free morning routine?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What practices help with self-acceptance?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I avoid negative influences?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay mentally strong under pressure?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are the benefits of gratitude journals?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I improve self-compassion daily?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I overcome feelings of worthlessness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I detach from toxic people?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the best way to quiet a busy mind?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay hopeful during recovery?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I build optimism step by step?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are calming hobbies for anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I shift my focus away from stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the role of nature in reducing stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I manage fear during uncertainty?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can gratitude meditation improve happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some fun activities that reduce stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I reframe negative experiences?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I accept things I cannot control?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are effective strategies to stop worrying?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to bring more joy into my day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can gratitude transform my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stay calm when plans change?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the impact of smiling on wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I simplify my life to reduce stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to regain positivity after setbacks?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does creativity play in healing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I stop guilt from overwhelming me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I calm myself before bed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to prevent emotional burnout?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are habits of mentally strong people?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can kindness improve mental wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What strategies help with mental clarity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to create a relaxing space at home?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I deal with rejection better?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are small wins to celebrate daily?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find calm during uncertainty?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I feel lighter emotionally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the best way to manage daily stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop worrying about things I can’t change?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I enjoy the present more?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are positive rituals for mornings?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to avoid burnout while studying?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the link between kindness and joy?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I relax my mind quickly?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I reduce exam stress naturally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are mindful eating habits?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to boost positivity through gratitude?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role do friends play in wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel more balanced emotionally?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage overthinking at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What practices help reduce daily worries?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I train my brain to relax?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I make time for self-care?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the power of smiling daily?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I be kinder to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I stop worrying at bedtime?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What daily gratitude rituals work best?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to overcome constant stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What hobbies bring joy and peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to reset my emotions after stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are practical steps for calmness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I manage emotions better?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I avoid spiraling thoughts?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the best way to cultivate gratitude?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find joy in little things?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I keep stress under control?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the role of breathing in relaxation?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay motivated while struggling?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are calming morning rituals?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to regain balance after stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can kindness reduce negativity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What strategies bring emotional peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I calm down quickly in public?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are short practices for mental clarity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to let go of unnecessary worries?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I feel mentally lighter?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the benefit of positive affirmations?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I handle stress without breaking down?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the fastest way to relax?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to build optimism in daily life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I reduce mental clutter?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I avoid stress eating?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the role of rest in mental wellbeing?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I reset my brain for calmness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does nature play in happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I avoid negativity from social media?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the best way to restore inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to reduce overthinking during exams?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can mindfulness improve happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What’s the role of humor in reducing stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay present and mindful?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I calm myself during panic?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does gratitude play in daily joy?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel more hopeful?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with imposter syndrome?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are the signs of mental burnout?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I build self-worth after a breakup?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop negative self-talk?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What's the best way to manage holiday stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more productive when unmotivated?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the importance of a mental health day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to handle criticism in a healthy way?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to improve focus when my mind feels scattered?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice self-care as a parent?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I cope with social pressure?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some relaxing hobbies for a quiet evening?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I become more emotionally intelligent?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to set boundaries with family members?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are the mental benefits of exercise?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my anxiety around public speaking?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the best way to forgive someone?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stay calm in stressful traffic?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to support a friend with anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop worrying about what others think?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What role does nutrition play in mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I feel more connected to my partner?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for dealing with rejection?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to quiet my mind for better sleep?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some healthy coping mechanisms for stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with seasonal affective disorder?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for managing financial stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How can I build a better relationship with myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some quick ways to de-stress?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How do I handle a bad day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice gratitude?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more present in daily life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some healthy ways to deal with anger?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to overcome a fear of change?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are the benefits of talking about your feelings?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage stress and anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some quick relaxation exercises?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to build a daily routine for a more peaceful life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the best way to let go of a grudge?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of worthlessness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice self-love?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to improve my mental clarity?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for dealing with sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find joy in small moments?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my focus?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to handle conflict in a relationship?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to boost my energy when I feel drained?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to let go of control?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with disappointment?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more patient with myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to get a better night's sleep?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to handle stress in a new job?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What is the importance of a morning routine for mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to cope with a difficult family member?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for managing stress at home?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find a mental health professional?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice forgiveness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a crisis?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to manage a panic attack?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more optimistic in daily life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for staying positive?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with emotional turmoil?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce negative thinking?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to stop dwelling on past mistakes?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice gratitude in a journal?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with loneliness in a new city?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my communication skills?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my anger?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a toxic coworker?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to build confidence and self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to manage stress and anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of inadequacy?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to practice self-care?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to improve my sleep for better mental health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find a good therapist?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a broken heart?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for living a happier life?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to get over a fear of flying?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to cope with loss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more grateful every day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to build resilience?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for better emotional health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with grief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to be more present?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage feelings of sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for improving my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of being overwhelmed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce social media anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more kind to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a difficult boss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my mental health at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a mental health crisis?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find a good therapist for me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to cope with loss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more grateful every day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to build resilience?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for better emotional health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with grief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to be more present?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage feelings of sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for improving my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of being overwhelmed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce social media anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more kind to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a difficult boss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my mental health at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a mental health crisis?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find a good therapist for me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to cope with loss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more grateful every day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to build resilience?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for better emotional health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with grief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to be more present?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage feelings of sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for improving my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of being overwhelmed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce social media anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more kind to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a difficult boss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my mental health at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a mental health crisis?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find a good therapist for me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to cope with loss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more grateful every day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to build resilience?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for better emotional health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with grief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to be more present?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage feelings of sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for improving my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of being overwhelmed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce social media anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more kind to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a difficult boss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my mental health at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a mental health crisis?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find a good therapist for me?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to cope with loss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to feel more grateful every day?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to build resilience?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to find inner peace?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for better emotional health?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with grief?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to be more present?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage feelings of sadness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some tips for improving my mindset?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with feelings of being overwhelmed?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to reduce social media anxiety?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to be more kind to myself?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to find happiness?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to deal with a difficult boss?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to improve my self-esteem?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "How to manage my mental health at work?", "label": INTENT_LABELS["mental wellbeing"]},
    {"text": "What are some ways to deal with a mental health crisis?", "label": INTENT_LABELS["mental wellbeing"]},
]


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


# First clean dataset
samples = clean_overly_similar_samples(samples)

# Then augment dataset
augmented_samples = augment_samples(samples, num_paraphrases=2, use_synonyms=True)
balanced_samples = balance_classes(augmented_samples)
ready_use_samples = encode_labels(balanced_samples, INTENT_LABELS)
print("="*80)
print("READY USE DATA.......")
print(json.dumps(ready_use_samples))

print(f"Original size: {len(samples)}")
print(f"Augmented size: {len(augmented_samples)}")
print(f"Balanced size: {len(balanced_samples)}")

# =========================================
# 🧠 Load / Train Intent Classifier (TinyBERT)
# =========================================
tokenizer_cls = AutoTokenizer.from_pretrained("prajjwal1/bert-tiny")
model_cls_path = "./intent_classifier"

if training_arg or not os.path.exists(model_cls_path):
    print("🔄 Training intent classifier...")

    dataset = Dataset.from_list(ready_use_samples)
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