import pprint
from concurrent.futures import ProcessPoolExecutor, as_completed

# Define the original data structure, assuming INTENT_LABELS is a dictionary
# that maps string numbers to integer labels.
INTENT_LABELS = {
    "0": 0,
    "1": 1,
    "2": 2,
    "3": 3
}


samples=[
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Explain",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Why is how can meditation improve my life important?",
    "label": 0
  },
  {
    "text": "Give",
    "label": 0
  },
  {
    "text": "Explainhowcanmeditationimprovemylifeinsimpleterms",
    "label": 0
  },
  {
    "text": "Give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "yo explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "Why",
    "label": 0
  },
  {
    "text": "Could you tell me how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Give me some tips on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Ineedhelpwithwhataresometipsformanaginganxiety",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Do you know how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Why",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Could you tell me how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain how can i reduce stress in simple terms",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Give",
    "label": 0
  },
  {
    "text": "I need help with what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Why is how can meditation improve my life important?",
    "label": 0
  },
  {
    "text": "Explain what are some tips for managing anxiety in simple terms",
    "label": 0
  },
  {
    "text": "Do you know how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "yo give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Any",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Could you tell me what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Do you know what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "HowshouldIapproachwhataresometipsformanaginganxiety",
    "label": 0
  },
  {
    "text": "Doyouknowhowcanireducestress",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Do you know what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "How should I approach how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Give me some tips on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "yo could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is how do i cope with loneliness important?",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "How",
    "label": 0
  },
  {
    "text": "Give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Explain",
    "label": 0
  },
  {
    "text": "Do you know what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "Do you know how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Give me some tips on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "HowshouldIapproachwhataresometipsformanaginganxiety",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "Explain how can i reduce stress in simple terms",
    "label": 0
  },
  {
    "text": "Give me some tips on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Could",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I need help with how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Couldyoutellmehowcanmeditationimprovemylife",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "Any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Couldyoutellmehowdoicopewithloneliness",
    "label": 0
  },
  {
    "text": "Any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain how can i reduce stress in simple terms",
    "label": 0
  },
  {
    "text": "yo give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Explain how can i reduce stress in simple terms",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Explain what are some tips for managing anxiety in simple terms",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain what are some tips for managing anxiety in simple terms",
    "label": 0
  },
  {
    "text": "Any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "yo give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "I need help with how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Give me some tips on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Any",
    "label": 0
  },
  {
    "text": "Give me some tips on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Give me some tips on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Do you know what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "I need help with what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Do you know how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Do",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "Do you know what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "How should I approach what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "How should I approach how can i reduce stress",
    "label": 0
  },
  {
    "text": "How should I approach what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "How should I approach how can i reduce stress",
    "label": 0
  },
  {
    "text": "yo explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Anyadviceonwhat’sthebestwaytostaypositive",
    "label": 0
  },
  {
    "text": "How should I approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I need help with how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "I",
    "label": 0
  },
  {
    "text": "Do you know what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Do you know how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "I need help with how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Do you know what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "How should I approach what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Do",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Why is how can meditation improve my life important?",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "Do you know what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "yo any advice on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "I need help with how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Why is how can meditation improve my life important?",
    "label": 0
  },
  {
    "text": "HowshouldIapproachhowcanireducestress",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "Any advice on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Give me some tips on what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "Give me some tips on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "How should I approach what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Could",
    "label": 0
  },
  {
    "text": "Do you know how can i reduce stress",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Any advice on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain what are some tips for managing anxiety in simple terms",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "Why is how can meditation improve my life important?",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "How should I approach what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "I need help with how can i reduce stress",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "Doyouknowhowcanireducestress",
    "label": 0
  },
  {
    "text": "How should I approach what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Give me some tips on how can i reduce stress",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Give me some tips on how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Could you tell me how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Do you know how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Why is what are some tips for managing anxiety important?",
    "label": 0
  },
  {
    "text": "Could you tell me how can i reduce stress",
    "label": 0
  },
  {
    "text": "Any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain how do i cope with loneliness in simple terms",
    "label": 0
  },
  {
    "text": "Could you tell me what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Do you know how can meditation improve my life",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Could you tell me how can i reduce stress",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I need help with how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "Explain what are some tips for managing anxiety in simple terms",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "Explain",
    "label": 0
  },
  {
    "text": "Could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Do you know how can meditation improve my life",
    "label": 0
  },
  {
    "text": "yo could you tell me what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "How",
    "label": 0
  },
  {
    "text": "I need help with what are some tips for managing anxiety",
    "label": 0
  },
  {
    "text": "Do you know what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "I need help with what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is what’s the best way to stay positive important?",
    "label": 0
  },
  {
    "text": "How should I approach how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "yo how should i approach how can meditation improve my life",
    "label": 0
  },
  {
    "text": "yo any advice on how do i cope with loneliness",
    "label": 0
  },
  {
    "text": "I",
    "label": 0
  },
  {
    "text": "Do you know what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "How should I approach what’s the best way to stay positive",
    "label": 0
  },
  {
    "text": "Why is how can i reduce stress important?",
    "label": 0
  },
  {
    "text": "Explain what’s the best way to stay positive in simple terms",
    "label": 0
  },
  {
    "text": "Explain how can meditation improve my life in simple terms",
    "label": 0
  },
  {
    "text": "How",
    "label": 0
  },
  {
    "text": "yo any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Do you know are avocados good for you",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Couldyoutellmehowmuchproteinshouldieatdaily",
    "label": 1
  },
  {
    "text": "Explain what foods help with weight loss in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on are avocados good for you",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Do you know what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why",
    "label": 1
  },
  {
    "text": "Any",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Give me some tips on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Why is how much protein should i eat daily important?",
    "label": 1
  },
  {
    "text": "Give me some tips on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Explain",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "Do you know are avocados good for you",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Give me some tips on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Give me some tips on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Could you tell me what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "Explain what foods help with weight loss in simple terms",
    "label": 1
  },
  {
    "text": "Whyiswhatshouldaveganeatforcalciumimportant?",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Why is how much protein should i eat daily important?",
    "label": 1
  },
  {
    "text": "Explain what foods help with weight loss in simple terms",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "Any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "yo could you tell me what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "How should I approach are avocados good for you",
    "label": 1
  },
  {
    "text": "Explain what should a vegan eat for calcium in simple terms",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Why is how much protein should i eat daily important?",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Could you tell me how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "Could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Could you tell me what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Do you know how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Anyadviceonareavocadosgoodforyou",
    "label": 1
  },
  {
    "text": "Anyadviceonwhatfoodshelpwithweightloss",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "Explain what should a vegan eat for calcium in simple terms",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "yo do you know are avocados good for you",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "Could you tell me are avocados good for you",
    "label": 1
  },
  {
    "text": "How",
    "label": 1
  },
  {
    "text": "Do you know how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I",
    "label": 1
  },
  {
    "text": "Do you know what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Give me some tips on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Ineedhelpwithhowmuchproteinshouldieatdaily",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Could you tell me how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Why is what’s the healthiest breakfast option important?",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "How",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Explain what’s the healthiest breakfast option in simple terms",
    "label": 1
  },
  {
    "text": "Could you tell me are avocados good for you",
    "label": 1
  },
  {
    "text": "Do",
    "label": 1
  },
  {
    "text": "Explain what’s the healthiest breakfast option in simple terms",
    "label": 1
  },
  {
    "text": "Explain what’s the healthiest breakfast option in simple terms",
    "label": 1
  },
  {
    "text": "Do",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Any",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could you tell me how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Whyisareavocadosgoodforyouimportant?",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Couldyoutellmewhatfoodshelpwithweightloss",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Could you tell me how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Anyadviceonareavocadosgoodforyou",
    "label": 1
  },
  {
    "text": "Explain how much protein should i eat daily in simple terms",
    "label": 1
  },
  {
    "text": "Do you know how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Doyouknowhowmuchproteinshouldieatdaily",
    "label": 1
  },
  {
    "text": "Explain what should a vegan eat for calcium in simple terms",
    "label": 1
  },
  {
    "text": "Explain what should a vegan eat for calcium in simple terms",
    "label": 1
  },
  {
    "text": "Why",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "Any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Any advice on are avocados good for you",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Explain what foods help with weight loss in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why",
    "label": 1
  },
  {
    "text": "Any",
    "label": 1
  },
  {
    "text": "Explain what’s the healthiest breakfast option in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Doyouknowwhatshouldaveganeatforcalcium",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Give me some tips on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Explain how much protein should i eat daily in simple terms",
    "label": 1
  },
  {
    "text": "Explain how much protein should i eat daily in simple terms",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Give me some tips on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Any advice on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "yo do you know how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Ineedhelpwithwhatfoodshelpwithweightloss",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Explain what should a vegan eat for calcium in simple terms",
    "label": 1
  },
  {
    "text": "Any",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "Any advice on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on are avocados good for you",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "I need help with what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could you tell me are avocados good for you",
    "label": 1
  },
  {
    "text": "I need help with what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "How should I approach what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "Explain what foods help with weight loss in simple terms",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Why is are avocados good for you important?",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "I need help with what foods help with weight loss",
    "label": 1
  },
  {
    "text": "I need help with what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Do",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "How should I approach are avocados good for you",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Could you tell me what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Give me some tips on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Why is what’s the healthiest breakfast option important?",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "Give me some tips on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Any advice on how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "yo could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Explain what’s the healthiest breakfast option in simple terms",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Any advice on what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Give me some tips on what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could you tell me how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "Any advice on are avocados good for you",
    "label": 1
  },
  {
    "text": "I need help with are avocados good for you",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "Why is how much protein should i eat daily important?",
    "label": 1
  },
  {
    "text": "Anyadviceonwhat’sthehealthiestbreakfastoption",
    "label": 1
  },
  {
    "text": "Do you know what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Any advice on are avocados good for you",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "How should I approach how much protein should i eat daily",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "How should I approach what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Give me some tips on what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Explain how much protein should i eat daily in simple terms",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "Do you know are avocados good for you",
    "label": 1
  },
  {
    "text": "How should I approach are avocados good for you",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "How",
    "label": 1
  },
  {
    "text": "Why is what should a vegan eat for calcium important?",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "How should I approach are avocados good for you",
    "label": 1
  },
  {
    "text": "Give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with what foods help with weight loss",
    "label": 1
  },
  {
    "text": "yo give me some tips on are avocados good for you",
    "label": 1
  },
  {
    "text": "Couldyoutellmewhatfoodshelpwithweightloss",
    "label": 1
  },
  {
    "text": "Why is how much protein should i eat daily important?",
    "label": 1
  },
  {
    "text": "I need help with what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "Do you know what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "Could you tell me what’s the healthiest breakfast option",
    "label": 1
  },
  {
    "text": "Do you know what foods help with weight loss",
    "label": 1
  },
  {
    "text": "Why is what foods help with weight loss important?",
    "label": 1
  },
  {
    "text": "Explain are avocados good for you in simple terms",
    "label": 1
  },
  {
    "text": "How should I approach what should a vegan eat for calcium",
    "label": 1
  },
  {
    "text": "I need help with workout routines for beginners",
    "label": 2
  },
  {
    "text": "I",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Could you tell me best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "How should I approach what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Any advice on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "How",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "Any advice on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "yo i need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Could you tell me what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Why is workout routines for beginners important?",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain what is the best way to get fit fast in simple terms",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain so is swimming good for muscles in simple terms",
    "label": 2
  },
  {
    "text": "Givemesometipsonbestexercisesforbuildingmuscle",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "Any advice on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "How should I approach best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "How",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Why is what is the best way to get fit fast important?",
    "label": 2
  },
  {
    "text": "Do you know workout routines for beginners",
    "label": 2
  },
  {
    "text": "Give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "I need help with workout routines for beginners",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Ineedhelpwithbestexercisesforbuildingmuscle",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Could you tell me best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Couldyoutellmesoisswimminggoodformuscles",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "yo give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Could you tell me best exercises for building muscle",
    "label": 2
  },
  {
    "text": "yo any advice on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Why is best exercises for building muscle important?",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "Explain so is swimming good for muscles in simple terms",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "Explainhowmanystepsshoulditakeeachdayinsimpleterms",
    "label": 2
  },
  {
    "text": "Do",
    "label": 2
  },
  {
    "text": "HowshouldIapproachworkoutroutinesforbeginners",
    "label": 2
  },
  {
    "text": "Could you tell me what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Why",
    "label": 2
  },
  {
    "text": "How should I approach what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Why is what is the best way to get fit fast important?",
    "label": 2
  },
  {
    "text": "Why is best exercises for building muscle important?",
    "label": 2
  },
  {
    "text": "Give",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Could you tell me what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "How",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Give me some tips on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Any advice on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "How should I approach what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "yo why is best exercises for building muscle important?",
    "label": 2
  },
  {
    "text": "Give me some tips on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Any",
    "label": 2
  },
  {
    "text": "I",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "yo could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "Could you tell me so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "Why is workout routines for beginners important?",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "yo give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Givemesometipsonwhatisthebestwaytogetfitfast",
    "label": 2
  },
  {
    "text": "Could you tell me what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Why is what is the best way to get fit fast important?",
    "label": 2
  },
  {
    "text": "I need help with workout routines for beginners",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "How",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "How should I approach so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "yo why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Could you tell me so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Do you know workout routines for beginners",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Any advice on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Give me some tips on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "Give",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain so is swimming good for muscles in simple terms",
    "label": 2
  },
  {
    "text": "yo i need help with what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Do",
    "label": 2
  },
  {
    "text": "How should I approach best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "yo give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Give me some tips on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "Do you know workout routines for beginners",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "Any advice on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Whyissoisswimminggoodformusclesimportant?",
    "label": 2
  },
  {
    "text": "Any",
    "label": 2
  },
  {
    "text": "Do you know what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "How should I approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Give me some tips on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Couldyoutellmeworkoutroutinesforbeginners",
    "label": 2
  },
  {
    "text": "Give me some tips on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Do you know workout routines for beginners",
    "label": 2
  },
  {
    "text": "Could you tell me so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Explain so is swimming good for muscles in simple terms",
    "label": 2
  },
  {
    "text": "Could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Could you tell me workout routines for beginners",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "Could you tell me so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Explain what is the best way to get fit fast in simple terms",
    "label": 2
  },
  {
    "text": "Why is workout routines for beginners important?",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "Why is best exercises for building muscle important?",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Couldyoutellmebestexercisesforbuildingmuscle",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "yo how should i approach how many steps should i take each day",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Whyissoisswimminggoodformusclesimportant?",
    "label": 2
  },
  {
    "text": "How should I approach best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with workout routines for beginners",
    "label": 2
  },
  {
    "text": "Explain best exercises for building muscle in simple terms",
    "label": 2
  },
  {
    "text": "Could you tell me best exercises for building muscle",
    "label": 2
  },
  {
    "text": "How should I approach workout routines for beginners",
    "label": 2
  },
  {
    "text": "Any advice on what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Any advice on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "Do you know best exercises for building muscle",
    "label": 2
  },
  {
    "text": "I need help with so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "Any advice on best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Do you know so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with how many steps should i take each day",
    "label": 2
  },
  {
    "text": "I need help with what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Why is so is swimming good for muscles important?",
    "label": 2
  },
  {
    "text": "Could you tell me how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Could you tell me what is the best way to get fit fast",
    "label": 2
  },
  {
    "text": "Any advice on workout routines for beginners",
    "label": 2
  },
  {
    "text": "Give me some tips on so is swimming good for muscles",
    "label": 2
  },
  {
    "text": "I need help with best exercises for building muscle",
    "label": 2
  },
  {
    "text": "How should I approach best exercises for building muscle",
    "label": 2
  },
  {
    "text": "Anyadviceonbestexercisesforbuildingmuscle",
    "label": 2
  },
  {
    "text": "Why is how many steps should i take each day important?",
    "label": 2
  },
  {
    "text": "Give me some tips on how many steps should i take each day",
    "label": 2
  },
  {
    "text": "Explain workout routines for beginners in simple terms",
    "label": 2
  },
  {
    "text": "Explain how many steps should i take each day in simple terms",
    "label": 2
  },
  {
    "text": "yo any advice on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "How",
    "label": 3
  },
  {
    "text": "How should I approach translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Explain tell me a joke in simple terms",
    "label": 3
  },
  {
    "text": "Explain tell me a joke in simple terms",
    "label": 3
  },
  {
    "text": "Explain who won the football match yesterday in simple terms",
    "label": 3
  },
  {
    "text": "yo explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "yo explain tell me a joke in simple terms",
    "label": 3
  },
  {
    "text": "Why is what’s the weather today important?",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "yo could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "I need help with who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Ineedhelpwithplaymyfavoritesong",
    "label": 3
  },
  {
    "text": "Doyouknowtranslatethissentenceintofrench",
    "label": 3
  },
  {
    "text": "Why is what’s the weather today important?",
    "label": 3
  },
  {
    "text": "Anyadviceonwhowonthefootballmatchyesterday",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Give me some tips on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me tell me a joke",
    "label": 3
  },
  {
    "text": "Why",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Give",
    "label": 3
  },
  {
    "text": "Couldyoutellmewhowonthefootballmatchyesterday",
    "label": 3
  },
  {
    "text": "Could you tell me tell me a joke",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Ineedhelpwithtranslatethissentenceintofrench",
    "label": 3
  },
  {
    "text": "Anyadviceonplaymyfavoritesong",
    "label": 3
  },
  {
    "text": "Any",
    "label": 3
  },
  {
    "text": "Do you know tell me a joke",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Give me some tips on translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with what’s the weather today",
    "label": 3
  },
  {
    "text": "Any advice on tell me a joke",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Give me some tips on play my favorite song",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Explain",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know tell me a joke",
    "label": 3
  },
  {
    "text": "Do you know tell me a joke",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Give me some tips on play my favorite song",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Any advice on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Why is who won the football match yesterday important?",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "Could you tell me play my favorite song",
    "label": 3
  },
  {
    "text": "Givemesometipsonwhowonthefootballmatchyesterday",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with play my favorite song",
    "label": 3
  },
  {
    "text": "Any",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Explain who won the football match yesterday in simple terms",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Explain tell me a joke in simple terms",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "Why is translate this sentence into french important?",
    "label": 3
  },
  {
    "text": "How should I approach tell me a joke",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Could",
    "label": 3
  },
  {
    "text": "Any advice on tell me a joke",
    "label": 3
  },
  {
    "text": "yo any advice on tell me a joke",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Why is who won the football match yesterday important?",
    "label": 3
  },
  {
    "text": "Give",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "Any",
    "label": 3
  },
  {
    "text": "I need help with what’s the weather today",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with what’s the weather today",
    "label": 3
  },
  {
    "text": "yo could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "How",
    "label": 3
  },
  {
    "text": "Why",
    "label": 3
  },
  {
    "text": "Couldyoutellmetranslatethissentenceintofrench",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me play my favorite song",
    "label": 3
  },
  {
    "text": "Do",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "yo how should i approach what’s the weather today",
    "label": 3
  },
  {
    "text": "yo any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "Anyadviceontellmeajoke",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "yo explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Give me some tips on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Why is who won the football match yesterday important?",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Give me some tips on play my favorite song",
    "label": 3
  },
  {
    "text": "Do you know play my favorite song",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "Explain tell me a joke in simple terms",
    "label": 3
  },
  {
    "text": "I need help with what’s the weather today",
    "label": 3
  },
  {
    "text": "Could you tell me tell me a joke",
    "label": 3
  },
  {
    "text": "Give me some tips on play my favorite song",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Why",
    "label": 3
  },
  {
    "text": "Why is play my favorite song important?",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "yo explain who won the football match yesterday in simple terms",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Why is who won the football match yesterday important?",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "Could you tell me play my favorite song",
    "label": 3
  },
  {
    "text": "yo how should i approach play my favorite song",
    "label": 3
  },
  {
    "text": "Give me some tips on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Why is translate this sentence into french important?",
    "label": 3
  },
  {
    "text": "Ineedhelpwithwhat’stheweathertoday",
    "label": 3
  },
  {
    "text": "Give me some tips on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "I need help with play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Any advice on tell me a joke",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Could you tell me play my favorite song",
    "label": 3
  },
  {
    "text": "Explain who won the football match yesterday in simple terms",
    "label": 3
  },
  {
    "text": "Give",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Give me some tips on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Explaintranslatethissentenceintofrenchinsimpleterms",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "Why is what’s the weather today important?",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Doyouknowtellmeajoke",
    "label": 3
  },
  {
    "text": "I need help with tell me a joke",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Give me some tips on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Why is play my favorite song important?",
    "label": 3
  },
  {
    "text": "Do you know play my favorite song",
    "label": 3
  },
  {
    "text": "Explain translate this sentence into french in simple terms",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Any advice on translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with tell me a joke",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "Give me some tips on what’s the weather today",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Give me some tips on tell me a joke",
    "label": 3
  },
  {
    "text": "How should I approach tell me a joke",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Explain who won the football match yesterday in simple terms",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Could you tell me tell me a joke",
    "label": 3
  },
  {
    "text": "Give me some tips on translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any",
    "label": 3
  },
  {
    "text": "Any advice on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "Give me some tips on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "How should I approach who won the football match yesterday",
    "label": 3
  },
  {
    "text": "yo i need help with play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with play my favorite song",
    "label": 3
  },
  {
    "text": "Do you know tell me a joke",
    "label": 3
  },
  {
    "text": "How should I approach play my favorite song",
    "label": 3
  },
  {
    "text": "Do you know tell me a joke",
    "label": 3
  },
  {
    "text": "Could you tell me translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on what’s the weather today",
    "label": 3
  },
  {
    "text": "Why",
    "label": 3
  },
  {
    "text": "Ineedhelpwithplaymyfavoritesong",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "I need help with what’s the weather today",
    "label": 3
  },
  {
    "text": "Could you tell me who won the football match yesterday",
    "label": 3
  },
  {
    "text": "yo any advice on play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "yo why is play my favorite song important?",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "I need help with translate this sentence into french",
    "label": 3
  },
  {
    "text": "Any advice on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Give me some tips on play my favorite song",
    "label": 3
  },
  {
    "text": "I need help with who won the football match yesterday",
    "label": 3
  },
  {
    "text": "How should I approach tell me a joke",
    "label": 3
  },
  {
    "text": "yo give me some tips on what’s the weather today",
    "label": 3
  },
  {
    "text": "Explain play my favorite song in simple terms",
    "label": 3
  },
  {
    "text": "Any",
    "label": 3
  },
  {
    "text": "I need help with play my favorite song",
    "label": 3
  },
  {
    "text": "Any advice on who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Any advice on tell me a joke",
    "label": 3
  },
  {
    "text": "Do you know who won the football match yesterday",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Could you tell me what’s the weather today",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  },
  {
    "text": "I",
    "label": 3
  },
  {
    "text": "Do you know what’s the weather today",
    "label": 3
  },
  {
    "text": "Do you know translate this sentence into french",
    "label": 3
  },
  {
    "text": "I need help with play my favorite song",
    "label": 3
  },
  {
    "text": "Why is tell me a joke important?",
    "label": 3
  },
  {
    "text": "Explain what’s the weather today in simple terms",
    "label": 3
  }
]
# Create a mapping dictionary for the numerical labels to their new string values.
label_map = {
    0: "mental wellbeing",
    1: "nutrition",
    2: "physical fitness",
    3: "invalid"
}

def process_sample_in_parallel(sample):
    """
    A function that processes a single sample. This function will be run by
    a separate process in the pool.
    """
    # Create a copy of the sample to avoid issues with processes modifying shared memory.
    processed_sample = sample.copy()
    current_label = processed_sample["label"]
    processed_sample["label"] = label_map.get(current_label, current_label)
    return processed_sample

def main():
    """
    The main function that manages the parallel execution using a ProcessPoolExecutor.
    """
    print("Starting parallel label replacement...")

    # We use a ProcessPoolExecutor, which is best for CPU-bound tasks because it
    # bypasses Python's Global Interpreter Lock (GIL) by using multiple processes.
    # The 'with' statement ensures the pool is properly shut down.
    with ProcessPoolExecutor() as executor:
        # The 'executor.map()' method applies the 'process_sample_in_parallel' function
        # to each item in the 'samples' list and returns an iterator of results.
        # This is the simplest way to use the executor for this kind of task.
        results_iterator = executor.map(process_sample_in_parallel, samples)
        
        # Convert the iterator to a list to get all the results at once.
        updated_samples = list(results_iterator)

    # Re-order the keys for a specific print format
    final_samples = []
    for sample in updated_samples:
        final_samples.append({
            'text': sample['text'],
            'label': sample['label']
        })

    print("\nParallel label replacement complete. Updated samples:")
    pprint.pprint(final_samples)

# The entry point of the program.
if __name__ == "__main__":
    main()
