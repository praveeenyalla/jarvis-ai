"""
JARVIS AI - Command Parser
Natural language understanding for intent detection and command parsing
"""
import re
from typing import Dict, Optional, List, Tuple

from utils.logger import logger

class CommandParser:
    """
    Parse natural language commands and detect intents
    """
    
    def __init__(self):
        """Initialize command parser"""
        logger.info("Initializing Command Parser")
        
        # Define intent patterns
        self.intent_patterns = {
            "research": [
                r"research\s+(.+)",
                r"look up\s+(.+)",
                r"find information about\s+(.+)",
                r"tell me about\s+(.+)",
                r"what (is|are)\s+(.+)",
                r"search for\s+(.+)"
            ],
            "file_operation": [
                r"(open|create|delete|move|copy)\s+(file|folder|directory)",
                r"list\s+(files|folders|directories)",
                r"show me\s+(files|folders)"
            ],
            "system_info": [
                r"(what's|what is)\s+(the\s+)?(time|date)",
                r"system\s+(status|info)",
                r"tell me\s+about\s+(yourself|system)"
            ],
            "knowledge_query": [
                r"(do you remember|recall)\s+(.+)",
                r"what did (we|I) talk about",
                r"previous conversation",
                r"knowledge about\s+(.+)"
            ],
            "preference": [
                r"(remember|save|set)\s+(that|this|my)\s+(.+)",
                r"my\s+(name|preference)\s+is\s+(.+)",
                r"call me\s+(.+)"
            ],
            "help": [
                r"help",
                r"what can you do",
                r"(show|list)\s+(your\s+)?capabilities",
                r"how (do|can) (you|I)"
            ],
            "status": [
                r"status",
                r"how are you",
                r"are you (working|operational)",
                r"system check"
            ]
        }
    
    def parse(self, user_input: str) -> Dict:
        """
        Parse user input and detect intent
        
        Args:
            user_input: User's input text
            
        Returns:
            Dictionary with intent, entities, and confidence
        """
        user_input_lower = user_input.lower().strip()
        
        # Detect intent
        intent, confidence, entities = self._detect_intent(user_input_lower)
        
        result = {
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "original_text": user_input
        }
        
        logger.debug(f"Parsed intent: {intent} (confidence: {confidence})")
        
        return result
    
    def _detect_intent(self, text: str) -> Tuple[str, float, Dict]:
        """
        Detect intent from text
        
        Returns:
            Tuple of (intent, confidence, entities)
        """
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    # Extract entities from capture groups
                    entities = {}
                    if match.groups():
                        entities["topic"] = match.groups()[-1].strip()
                    
                    # Confidence based on pattern specificity
                    confidence = 0.9 if len(match.groups()) > 0 else 0.7
                    
                    return intent, confidence, entities
        
        # No specific intent detected
        return "general", 0.5, {}
    
    def extract_research_topic(self, user_input: str) -> Optional[str]:
        """
        Extract research topic from user input
        
        Args:
            user_input: User's input
            
        Returns:
            Research topic if detected
        """
        parsed = self.parse(user_input)
        
        if parsed["intent"] == "research":
            return parsed["entities"].get("topic")
        
        return None
    
    def is_question(self, text: str) -> bool:
        """Check if text is a question"""
        question_words = ["what", "when", "where", "who", "why", "how", "which", "can", "could", "would", "should", "is", "are", "do", "does"]
        text_lower = text.lower().strip()
        
        # Check for question mark
        if "?" in text:
            return True
        
        # Check for question words at start
        first_word = text_lower.split()[0] if text_lower.split() else ""
        if first_word in question_words:
            return True
        
        return False
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract key terms from text"""
        # Simple keyword extraction
        # Remove common words
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", 
                     "of", "with", "by", "from", "as", "is", "was", "are", "were"}
        
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 3]
        
        return keywords[:5]  # Return top 5 keywords
