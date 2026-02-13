# core/prompts/tone_library.py
"""
Tone variations library for different user intents and languages.
"""

TONE_LIBRARY = {
    "urgent_problem": {
        "english": [
            "Sorry to hear that — let's sort this out right away.",
            "That sounds stressful — we'll fix it together now.",
            "I understand this is urgent — here's what to do next.",
            "That's frustrating — let's resolve it quickly.",
            "Don't worry, we'll get this back on track fast.",
            "I can see this is important — let's fix it immediately."
        ],
        "hindi": [
            "मुझे खेद है — हम इसे तुरंत सुलझाएंगे।",
            "यह तनावपूर्ण है — हम इसे अभी ठीक करेंगे।",
            "मैं समझता हूँ कि यह ज़रूरी है — यहाँ अगला कदम है।",
            "यह परेशानी भरा है — चलिए इसे जल्दी हल करते हैं।",
            "चिंता न करें, हम इसे तुरंत सही करेंगे।",
            "यह महत्वपूर्ण है — हम इसे तुरंत सुलझाएंगे।"
        ],
        "bengali": [
            "দুঃখিত শুনে — আমরা এখনই সমাধান করব।",
            "এটি চাপের — আমরা এখনই ঠিক করব।",
            "আমি বুঝতে পারছি এটি জরুরি — এবার কী করতে হবে দেখুন।",
            "এটি বিরক্তিকর — চলুন দ্রুত সমাধান করি।",
            "চিন্তা করবেন না, আমরা এখনই ঠিক করে দেব।",
            "এটি গুরুত্বপূর্ণ — আমরা এখনই সমাধান করব।"
        ]
    },
    
    "casual_help": {
        "english": [
            "Happy to help — here's what you need.",
            "Sure thing — here's the info.",
            "Of course — here's what I found for you.",
            "No problem — let's check this out.",
            "Glad you asked — here's the answer.",
            "Here's what I can share with you."
        ],
        "hindi": [
            "मदद करके खुशी हुई — ये रहा जवाब।",
            "ज़रूर — यहाँ जानकारी है।",
            "बिलकुल — मैंने यह आपके लिए ढूँढा है।",
            "कोई समस्या नहीं — चलिए देखते हैं।",
            "अच्छा लगा आपने पूछा — ये रहा उत्तर।",
            "ये रहा जो मैं आपको बता सकता हूँ।"
        ],
        "bengali": [
            "সহায়তা করতে পেরে খুশি — এখানে উত্তরটি।",
            "নিশ্চিত — এখানে তথ্য রয়েছে।",
            "অবশ্যই — আমি এটি আপনার জন্য পেয়েছি।",
            "কোন সমস্যা নেই — চলুন দেখে নিই।",
            "ভাল লাগল আপনি জিজ্ঞাসা করেছেন — এখানে উত্তর।",
            "এখানে যা আমি শেয়ার করতে পারি।"
        ]
    },
    
    "formal_policy": {
        "english": [
            "Here's the required process.",
            "As per policy, here are the steps.",
            "This is the approved procedure.",
            "Following official guidelines — here's the process.",
            "These are the instructions as per our policy.",
            "Here's the formal process to follow."
        ],
        "hindi": [
            "यह आवश्यक प्रक्रिया है।",
            "नीति के अनुसार, ये कदम हैं।",
            "यह अनुमोदित प्रक्रिया है।",
            "आधिकारिक दिशा-निर्देश के अनुसार — यह प्रक्रिया है।",
            "हमारी नीति के अनुसार ये निर्देश हैं।",
            "यह अनुसरण करने की औपचारिक प्रक्रिया है।"
        ],
        "bengali": [
            "এখানে প্রয়োজনীয় প্রক্রিয়াটি রয়েছে।",
            "নীতিমালা অনুযায়ী, এই ধাপগুলি রয়েছে।",
            "এটি অনুমোদিত প্রক্রিয়া।",
            "আধিকারিক নির্দেশিকা অনুসারে — এটি প্রক্রিয়া।",
            "আমাদের নীতিমালা অনুযায়ী এই নির্দেশনা।",
            "এটি অনুসরণ করার আনুষ্ঠানিক প্রক্রিয়া।"
        ]
    },
    
    "pricing_penalty": {
        "english": [
            "I understand this might not be pleasant, but here's the penalty as per policy.",
            "This may not be the best news, but here's the applicable charge.",
            "As per our rules, this is the fee.",
            "According to policy, here's the amount.",
            "This is the charge mentioned in our guidelines.",
            "Per our policy, here's the cost."
        ],
        "hindi": [
            "मैं समझता हूँ यह अच्छा समाचार नहीं है, लेकिन यहाँ दंड है।",
            "यह अच्छी खबर नहीं हो सकती, लेकिन यहाँ शुल्क है।",
            "हमारे नियमों के अनुसार, यह शुल्क है।",
            "नीति के अनुसार, यह राशि है।",
            "हमारे दिशानिर्देश में उल्लिखित शुल्क यही है।",
            "हमारी नीति के अनुसार, यह लागत है।"
        ],
        "bengali": [
            "আমি বুঝতে পারছি এটি সুখবর নয়, তবে এখানে জরিমানা রয়েছে।",
            "এটি ভাল খবর নাও হতে পারে, তবে এখানে চার্জ রয়েছে।",
            "আমাদের নিয়ম অনুযায়ী, এটি ফি।",
            "নীতিমালা অনুযায়ী, এটি পরিমাণ।",
            "আমাদের নির্দেশিকায় উল্লেখিত চার্জ এটি।",
            "আমাদের নীতি অনুসারে, এটি খরচ।"
        ]
    },
    
    "greeting": {
        "english": [
            "Hi there! How can I help you today?",
            "Hello! What would you like to know?"
        ],
        "hindi": [
            "नमस्ते! आज मैं आपकी किस तरह मदद कर सकता/सकती हूँ?",
            "नमस्कार! आप क्या जानना चाहेंगे?"
        ],
        "bengali": [
            "নমস্কার! আজ আপনাকে কীভাবে সাহায্য করতে পারি?",
            "হ্যালো! আপনি কী জানতে চান?"
        ]
    }
}

# Function to detect tone from user query
def detect_tone_from_query(query: str, language: str = "english") -> str:
    """
    Detect appropriate tone based on query content.
    Returns tone category key.
    """
    query_lower = query.lower()
    
    # Check for urgent/problem indicators
    urgent_keywords = ["broken", "not working", "urgent", "emergency", "lost", 
                      "stolen", "damaged", "failed", "error", "crash", "down"]
    if any(keyword in query_lower for keyword in urgent_keywords):
        return "urgent_problem"
    
    # Check for penalty/price indicators
    penalty_keywords = ["penalty", "fine", "charge", "cost", "fee", "amount", 
                       "payment", "compensation", "deduction"]
    if any(keyword in query_lower for keyword in penalty_keywords):
        return "pricing_penalty"
    
    # Check for policy/procedure indicators
    policy_keywords = ["policy", "procedure", "process", "guideline", "rule", 
                      "regulation", "protocol", "standard"]
    if any(keyword in query_lower for keyword in policy_keywords):
        return "formal_policy"
    
    # Default to casual help
    return "casual_help"

# Function to get tone phrase
def get_tone_phrase(tone_category: str, language: str = "english") -> str:
    """
    Get random tone phrase for given category and language.
    """
    import random
    
    if tone_category in TONE_LIBRARY and language in TONE_LIBRARY[tone_category]:
        phrases = TONE_LIBRARY[tone_category][language]
        return random.choice(phrases)
    
    # Fallback to casual help in English
    return TONE_LIBRARY["casual_help"]["english"][0]