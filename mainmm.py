# import json
# import random
# from concurrent.futures import ProcessPoolExecutor

# # Intent labels
# INTENT_LABELS = {
#     "mental wellbeing": 0,
#     "nutrition": 1,
#     "physical fitness": 2,
#     "invalid": 3,
# }

# # Prompt pools
# mental_wellbeing_prompts = [
#     "How can I reduce stress?",
#     "What are some tips for managing anxiety?",
#     "How do I cope with loneliness?",
#     "How can meditation improve my life?",
#     "What’s the best way to stay positive?",
# ]

# nutrition_prompts = [
#     "What foods help with weight loss?",
#     "Are avocados good for you?",
#     "How much protein should I eat daily?",
#     "What should a vegan eat for calcium?",
#     "What’s the healthiest breakfast option?",
# ]

# physical_fitness_prompts = [
#     "Best exercises for building muscle?",
#     "So is swimming good for muscles?",
#     "How many steps should I take each day?",
#     "Workout routines for beginners?",
#     "What is the best way to get fit fast?",
# ]

# invalid_prompts = [
#     "Who won the football match yesterday?",
#     "Tell me a joke",
#     "What’s the weather today?",
#     "Translate this sentence into French",
#     "Play my favorite song",
# ]

# # Templates
# templates = [
#     "Could you tell me {}",
#     "Any advice on {}",
#     "Do you know {}",
#     "Explain {} in simple terms",
#     "Why is {} important?",
#     "Give me some tips on {}",
#     "How should I approach {}",
#     "I need help with {}",
# ]

# later_samples=[{'label': 'nutrition', 'text': 'can i grow fatter?'},
#  {'label': 'mental wellbeing', 'text': 'wh123y do people experience stress?'},
#  {'label': 'nutrition',
#   'text': 'can one become healthy by taking only fruits?'},
#  {'label': 'mental wellbeing', 'text': 'i need to calm my mind'},
#  {'label': 'physical fitness', 'text': 'how to remove muscle pulls'},
#  {'label': 'physical fitness', 'text': 'how to have more muscular body'},     
#  {'label': 'invalid', 'text': 'who is the best player'},
#  {'label': 'invalid', 'text': 'can i become the best'},
#  {'label': 'mental wellbeing', 'text': 'why is everyone angry at me today?'},
#  {'label': 'mental wellbeing', 'text': 'so i can relieve stress?'},
#  {'label': 'nutrition',
#   'text': 'tell me a solution to affordable food and healthy ones'},
#  {'label': 'nutrition', 'text': 'is it healthy to eat raw meat?'},
#  {'label': 'physical fitness',
#   'text': 'how can i run ten kilometers in ten days?'},
#  {'label': 'physical fitness', 'text': 'how do athetes maintain their bodies'},
#  {'label': 'mental wellbeing',
#   'text': 'are you fine with me revealing my problems to you?'},
#  {'label': 'invalid', 'text': 'tell me something about any country'},
#  {'label': 'invalid',
#   'text': 'could you solve for me this mathematical problem?'},
#  {'label': 'mental wellbeing',
#   'text': 'just say if i should avoid stress relievers or not'},
#  {'label': 'mental wellbeing',
#   'text': 'how do i gain the most from a mental related therapy?'},
#  {'label': 'nutrition',
#   'text': 'how do i gain the most in a talk with a nutritionist'},
#  {'label': 'nutrition',
#   'text': 'so is it true that an apple a day keeps the doctor away?'},
#  {'label': 'nutrition', 'text': 'can i increase cholestrol intake?'},
#  {'label': 'physical fitness',
#   'text': 'which are the best shoes for training to run?'},
#  {'label': 'physical fitness',
#   'text': 'which is the best exercise in an urban setting?'},
#  {'label': 'nutrition', 'text': 'is stretching considered an exercise?'},
#  {'label': 'invalid', 'text': 'who colonised Kenya?'},
#  {'label': 'invalid',
#   'text': 'What does it mean to gain independence for a country?'},
#  {'label': 'invalid', 'text': 'How do i obtain a visa?'},
#  {'label': 'mental wellbeing', 'text': 'how can i socialize better?'},
#  {'label': 'nutrition', 'text': 'how do i eat well?'},
#  {'label': 'physical fitness', 'text': 'how do i exercise well?'},
#  {'label': 'invalid', 'text': 'how to cross a road'},
#  {'label': 'invalid', 'text': 'how can i fly to space?'},
#  {'label': 'invalid', 'text': 'how to stop a vehicle'},
#  {'label': 'invalid', 'text': 'how to get rich'},
#  {'label': 'invalid', 'text': 'Who is the richest man in the world?'},
#  {'label': 'physical fitness', 'text': 'can i grow stronger?'},
#  {'label': 'physical fitness', 'text': 'why do i have weak muscles?'},
#  {'label': 'physical fitness', 'text': 'what is muscle tone?'},
#  {'label': 'physical fitness', 'text': 'is hiking a good exercise?'},
#  {'label': 'physical fitness', 'text': 'i love swimming alot'},
#  {'label': 'nutrition', 'text': 'i like eating fish'},
#  {'label': 'nutrition',
#   'text': 'how do i avoid forming carcinogen while cooking?'},
#  {'label': 'nutrition', 'text': 'what is the best diet for a sick person?'},
#  {'label': 'nutrition', 'text': 'can i eat while standing?'},
#  {'label': 'nutrition', 'text': 'should i eat three meals a day?'},
#  {'label': 'mental wellbeing', 'text': 'I made a friend today?'},
#  {'label': 'mental wellbeing',
#   'text': 'I have this bad company of people i walk with could you help me '
#           'with how i can stop being with them?'},
#  {'label': 'mental wellbeing',
#   'text': "My best friend doesn't like me anymore"},
#  {'label': 'mental wellbeing', 'text': 'i broke up with her'},
#  {'label': 'invalid', 'text': 'so get me a nice piece of clothes i can wear'},
#  {'label': 'mental wellbeing',
#   'text': 'everything is falling apart in my life right now'}
#  ]

# later_samples+=[
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the best workout routine for beginners?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What\u2019s the best time of day to exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are effective bodyweight exercises for building muscle?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I track progress in strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I create a balanced fitness plan?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of yoga for physical fitness?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What's the difference between aerobic and anaerobic exercise?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How often should I exercise per week for strength training?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How can I improve my cardiovascular endurance?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "How do I prevent injuries during workouts?",
#     "label": "physical fitness"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are plant-based protein sources?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What foods are high in fiber?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are healthy meal ideas for weight loss?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are good snacks for energy during the day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What are the benefits of intermittent fasting?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much water should I drink per day?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "What vitamins are essential for overall health?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How do I maintain a balanced diet on a budget?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How can I reduce sugar in my diet?",
#     "label": "nutrition"
#   },
#   {
#     "text": "How much protein do I need daily for muscle growth?",
#     "label": "nutrition"
#   }
# ]

# later_samples+=[{'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'}, 
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'}, 
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'}, 
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'How can stretching improve overall performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'nutrition',
#   'text': 'What are the healthiest snacks for weight management?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition',
#   'text': 'How can I reduce sugar without losing energy?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'nutrition',
#   'text': 'What are the best high-protein breakfast options?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'How can I read nutrition labels effectively?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I stay motivated to work out regularly?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'nutrition',
#   'text': 'How do vitamins and minerals support overall health?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'nutrition',
#   'text': "What's the difference between whole grains and refined grains?"},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition',
#   'text': 'How much water should I drink in a day for good health?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'},
#  {'label': 'physical_fitness',
#   'text': 'What role does posture play in fitness performance?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve my endurance without running long distances?'},
#  {'label': 'nutrition', 'text': 'What role do healthy fats play in nutrition?'},
#  {'label': 'nutrition', 'text': 'What are the benefits of plant-based diets?'},
#  {'label': 'nutrition', 'text': 'What foods help improve digestion naturally?'},
#  {'label': 'nutrition',
#   'text': 'What are some budget-friendly healthy meal ideas?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition', 'text': 'What foods support a healthy immune system?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': "What's a good beginner-friendly bodyweight workout routine?"},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the benefits of HIIT for fat loss?'},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'physical_fitness',
#   'text': 'What are some good exercises for lower back strength?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'physical_fitness',
#   'text': 'What are the best strength exercises for building muscle at home?'},
#  {'label': 'nutrition', 'text': 'What foods support brain health and memory?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "
#           'training?'},
#  {'label': 'physical_fitness',
#   'text': 'How can I improve flexibility with daily habits?'},
#  {'label': 'physical_fitness',
#   'text': 'How can circuit training improve cardiovascular fitness?'},
#  {'label': 'physical_fitness',
#   'text': "What's the best way to track my fitness progress?"},
#  {'label': 'physical_fitness',
#   'text': 'What exercises help improve balance and stability?'},
#  {'label': 'physical_fitness',
#   'text': "What's the difference between strength training and hypertrophy "},                                                  
#  {'label': 'nutrition', 'text': 'What foods support brain health and memo'},
#   {'label': 'physical_fitness',                                           
#   'text': 'How can I avoid injuries while lifting weights?'},
#  {'label': 'nutrition',
#   'text': 'How can I balance carbs, fats, and proteins in my meals?'},
#  {'label': 'nutrition', 'text': 'How much fiber should I include daily?'},
#  {'label': 'physical_fitness',
#   'text': 'How many rest days should I take each week?'}
#  ]

# # Noise injection
# def maybe_add_noise(text: str) -> str:
#     r = random.random()
#     if r < 0.05:  # Typos
#         return text.replace(" ", "")  
#     elif r < 0.1:  # Slang
#         return "yo " + text.lower()
#     elif r < 0.15:  # Incomplete
#         return text.split()[0]
#     return text

# # Expansion logic
# def expand_prompts(base_prompts, label, count):
#     samples = []
#     for _ in range(count):
#         base = random.choice(base_prompts).rstrip("?")
#         template = random.choice(templates)
#         prompt = template.format(base.lower())
#         prompt = prompt[0].upper() + prompt[1:]
#         prompt = maybe_add_noise(prompt)
#         samples.append({"text": prompt, "label": label})
#     return samples

# # Worker wrapper
# def expand_chunk(args):
#     return expand_prompts(*args)

# def main():
#     jobs = [
#         (mental_wellbeing_prompts, INTENT_LABELS["mental wellbeing"], 250),
#         (nutrition_prompts, INTENT_LABELS["nutrition"], 250),
#         (physical_fitness_prompts, INTENT_LABELS["physical fitness"], 250),
#         (invalid_prompts, INTENT_LABELS["invalid"], 250),
#     ]

#     samples = []
#     with ProcessPoolExecutor() as executor:
#         for result in executor.map(expand_chunk, jobs):
#             samples.extend(result)

#     samples+=later_samples
#     with open("samples.json", "w", encoding="utf-8") as f:
#         json.dump(samples, f, indent=2, ensure_ascii=False)

#     print(f"✅ Generated {len(samples)} samples into samples.json")

# if __name__ == "__main__":
#     main()
