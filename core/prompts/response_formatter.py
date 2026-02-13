# core/prompts/response_formatter.py - IMPROVED
"""
Enhanced response formatter with robust language detection.
"""

import re
from typing import List, Dict, Any


class ResponseFormatter:
    """Formats chatbot responses with proper language handling."""
    
    def __init__(self, llm=None):
        self.llm = llm
    
    def detect_language(self, text: str) -> str:
        """
        Robust language detection.
        Priority: Native script > Romanized patterns > English (default)
        
        Returns: 'bengali', 'hindi', or 'english'
        """
        if not text or len(text.strip()) < 2:
            return "english"
        
        # Step 1: Check for native scripts (most reliable)
        hindi_chars = re.compile(r'[\u0900-\u097F]')
        bengali_chars = re.compile(r'[\u0980-\u09FF]')
        
        hindi_count = len(hindi_chars.findall(text))
        bengali_count = len(bengali_chars.findall(text))
        
        if hindi_count >= 3:
            print(f"   ✅ Language: HINDI (native script)")
            return "hindi"
        elif bengali_count >= 3:
            print(f"   ✅ Language: BENGALI (native script)")
            return "bengali"
        
        # Step 2: Check for romanized keywords
        text_lower = text.lower()
        
        # Bengali romanized patterns (expanded)
        bengali_patterns = [
            'kivabe', 'keno', 'kotha', 'kaj', 'karchena', 'korbo', 'kore',
            'hobe', 'hobena', 'hoche', 'hoyeche', 'hoini', 'hariye', 'gele',
            'amake', 'amar', 'apni', 'apnake', 'tomar', 'tumi',
            'koren', 'koro', 'korte', 'kortam', 'korchi', 'korbe',
            'laptop', 'ticket', 'raise', 'karbo', 'thik', 'samadhan'
        ]
        
        # Hindi romanized patterns (expanded)
        hindi_patterns = [
            'kaise', 'kya', 'kyu', 'kaha', 'kab', 'kaun', 'kyun',
            'hai', 'hain', 'nahi', 'nahin', 'kar', 'karo', 'kare',
            'chahiye', 'karna', 'karenge', 'karega', 'kiya',
            'mera', 'mujhe', 'tumhe', 'aapko', 'mere', 'mujhko',
            'ho', 'hoga', 'hua', 'hoti', 'hote', 'the', 'tha',
            'laptop', 'kho', 'theek', 'kaam', 'kharab'
        ]
        
        # Count pattern matches
        bengali_score = sum(1 for pattern in bengali_patterns if pattern in text_lower)
        hindi_score = sum(1 for pattern in hindi_patterns if pattern in text_lower)
        
        # Decide based on scores
        if bengali_score >= 2:
            print(f"   ✅ Language: BENGALI (romanized, score={bengali_score})")
            return "bengali"
        elif hindi_score >= 2:
            print(f"   ✅ Language: HINDI (romanized, score={hindi_score})")
            return "hindi"
        elif bengali_score > 0:
            print(f"   ✅ Language: BENGALI (weak signal, score={bengali_score})")
            return "bengali"
        elif hindi_score > 0:
            print(f"   ✅ Language: HINDI (weak signal, score={hindi_score})")
            return "hindi"
        
        # Step 3: Default to English
        print(f"   ✅ Language: ENGLISH (default)")
        return "english"
    
    @staticmethod
    def format_fallback_response(language: str = "english") -> str:
        """Format fallback response when no information found."""
        fallback_messages = {
            "english": (
                "I couldn't find this information in our IT policy documents.\n\n"
                "**For immediate assistance:**\n"
                "📞 Call: +91-6292281738\n"
                "✉️ Email: it@sampurna.co.in"
            ),
            "hindi": (
                "मुझे IT नीति दस्तावेज़ों में यह जानकारी नहीं मिली।\n\n"
                "**तत्काल सहायता के लिए:**\n"
                "📞 कॉल करें: +91-6292281738\n"
                "✉️ ईमेल: it@sampurna.co.in"
            ),
            "bengali": (
                "আমি আমাদের IT নীতি নথিতে এই তথ্য পাইনি।\n\n"
                "**তাৎক্ষণিক সহায়তার জন্য:**\n"
                "📞 কল করুন: +91-6292281738\n"
                "✉️ ইমেইল: it@sampurna.co.in"
            )
        }
        
        return fallback_messages.get(language, fallback_messages["english"])
    
    @staticmethod
    def extract_checklist_steps(text: str) -> List[str]:
        """
        Extract checklist steps from document text.
        Removes "Checklist X.Y" prefixes.
        """
        steps = []
        
        # Pattern: Checklist X.Y: <instruction>
        pattern = r'Checklist\s+\d+\.\d+:\s*(.+?)(?=\n|$)'
        matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            step = match.strip()
            if step:
                steps.append(step)
        
        return steps
    
    @staticmethod
    def format_troubleshooting_response(
        issue_title: str,
        steps: List[str],
        language: str = "english",
        current_step: int = 0
    ) -> str:
        """
        Format a troubleshooting response with steps.
        """
        if not steps:
            return ResponseFormatter.format_fallback_response(language)
        
        # Language-specific labels
        labels = {
            "english": {
                "acknowledgment": "Let me help you troubleshoot this systematically.",
                "steps_intro": "Here are the steps we'll follow:",
                "current": "✅ Current Step:",
                "ask": "Please perform this step and let me know the result."
            },
            "hindi": {
                "acknowledgment": "मैं इसे व्यवस्थित रूप से ठीक करने में मदद करता हूं।",
                "steps_intro": "हम इन चरणों का पालन करेंगे:",
                "current": "✅ वर्तमान चरण:",
                "ask": "कृपया यह चरण करें और मुझे परिणाम बताएं।"
            },
            "bengali": {
                "acknowledgment": "আমি আপনাকে পদ্ধতিগতভাবে সমস্যা সমাধানে সাহায্য করব।",
                "steps_intro": "আমরা এই ধাপগুলি অনুসরণ করব:",
                "current": "✅ বর্তমান ধাপ:",
                "ask": "দয়া করে এই ধাপটি সম্পন্ন করুন এবং আমাকে ফলাফল জানান।"
            }
        }
        
        lang_labels = labels.get(language, labels["english"])
        
        # Build response
        response_parts = [
            lang_labels["acknowledgment"],
            f"\n**{issue_title}**\n",
            lang_labels["steps_intro"],
            ""
        ]
        
        # Add all steps
        for i, step in enumerate(steps, 1):
            marker = "✅" if i < current_step else "☐"
            response_parts.append(f"{marker} Step {i}: {step}")
        
        # Add current step prompt
        if current_step == 0:
            response_parts.append(f"\n{lang_labels['current']} 1")
            response_parts.append(steps[0] if steps else "")
        elif current_step < len(steps):
            response_parts.append(f"\n{lang_labels['current']} {current_step + 1}")
            response_parts.append(steps[current_step])
        
        response_parts.append(f"\n{lang_labels['ask']}")
        
        return "\n".join(response_parts)
    
    @staticmethod
    def detect_user_intent(text: str) -> str:
        """
        Detect user intent from message.
        Returns: 'completed_step', 'issue_not_resolved', 'issue_resolved', 'clarification', 'new_query'
        """
        text_lower = text.lower()
        
        # Check for completion signals
        completion_signals = [
            'yes', 'done', 'completed', 'finished', 'ok', 'okay',
            'han', 'haan', 'ho gaya', 'kar diya',  # Hindi
            'hyan', 'hoeche', 'korchi', 'hoye gelo'  # Bengali
        ]
        
        if any(signal in text_lower for signal in completion_signals):
            return 'completed_step'
        
        # Check for resolution signals
        resolution_signals = [
            'fixed', 'working', 'resolved', 'solved',
            'theek ho gaya', 'kaam kar raha',  # Hindi
            'thik hoye geche', 'kaj korche'  # Bengali
        ]
        
        if any(signal in text_lower for signal in resolution_signals):
            return 'issue_resolved'
        
        # Check for negative signals
        negative_signals = [
            'no', 'not working', 'still', 'same issue',
            'nahi', 'nahin', 'abhi bhi',  # Hindi
            'na', 'hoini', 'ekhono'  # Bengali
        ]
        
        if any(signal in text_lower for signal in negative_signals):
            return 'issue_not_resolved'
        
        # Check for clarification requests
        clarification_signals = ['what', 'how', 'why', 'kya', 'kaise', 'keno', 'kivabe']
        
        if any(signal in text_lower for signal in clarification_signals):
            return 'clarification'
        
        return 'new_query'