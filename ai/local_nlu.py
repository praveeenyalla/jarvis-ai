"""
JARVIS AI - Custom NLU Engine
Natural Language Understanding built from scratch
"""
import re
import math
from collections import Counter, defaultdict
from typing import Dict, List, Tuple, Optional
import json
from pathlib import Path

from utils.logger import logger
from utils.utils import clean_text

class CustomNLU:
    """
    Custom Natural Language Understanding engine
    Built from scratch without external NLP libraries
    """
    
    def __init__(self, data_dir: Path):
        """Initialize NLU engine"""
        self.data_dir = data_dir
        self.intents = {}
        self.patterns = {}
        self.entity_patterns = {}
        self.word_importance = Counter()
        self.vocabulary = set()
        
        # Load intent database
        self.load_intents()
        
        logger.info("Custom NLU Engine initialized")
    
    def load_intents(self):
        """Load intent patterns from file"""
        intent_file = self.data_dir / "intents.json"
        
        if intent_file.exists():
            with open(intent_file, 'r', encoding='utf-8') as f:
                self.intents = json.load(f)
            logger.info(f"Loaded {len(self.intents)} intents")
        else:
            # Default intents
            self.intents = {
                "greet": {
                    "patterns": ["hello", "hi", "hey", "greetings", "good morning", "good evening"],
                    "keywords": ["hello", "hi", "hey", "morning", "evening", "greetings"],
                    "confidence_threshold": 0.6
                },
                "farewell": {
                    "patterns": ["bye", "goodbye", "see you", "exit", "quit"],
                    "keywords": ["bye", "goodbye", "exit", "quit", "later"],
                    "confidence_threshold": 0.7
                },
                "research": {
                    "patterns": ["research", "look up", "find information", "search for", "tell me about", "what is", "what are"],
                    "keywords": ["research", "search", "find", "information", "what", "about", "tell"],
                    "confidence_threshold": 0.6
                },
                "status": {
                    "patterns": ["status", "how are you", "are you working", "system check"],
                    "keywords": ["status", "working", "operational", "system", "check"],
                    "confidence_threshold": 0.7
                },
                "help": {
                    "patterns": ["help", "what can you do", "capabilities", "how to"],
                    "keywords": ["help", "capabilities", "can", "do", "how"],
                    "confidence_threshold": 0.7
                },
                "knowledge_query": {
                    "patterns": ["remember", "recall", "what did we talk about", "previous conversation"],
                    "keywords": ["remember", "recall", "previous", "talked", "conversation"],
                    "confidence_threshold": 0.6
                },
                "thank": {
                    "patterns": ["thank you", "thanks", "appreciate"],
                    "keywords": ["thank", "thanks", "appreciate"],
                    "confidence_threshold": 0.8
                }
            }
            self.save_intents()
    
    def save_intents(self):
        """Save intent database"""
        intent_file = self.data_dir / "intents.json"
        with open(intent_file, 'w', encoding='utf-8') as f:
            json.dump(self.intents, f, indent=2)
    
    def tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        # Convert to lowercase and clean
        text = clean_text(text.lower())
        # Split on whitespace and punctuation
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def calculate_tfidf_score(self, tokens: List[str], keywords: List[str]) -> float:
        """Calculate TF-IDF-like score for keyword matching"""
        if not tokens or not keywords:
            return 0.0
        
        # Term frequency in input
        token_counts = Counter(tokens)
        
        # Calculate score
        score = 0.0
        for keyword in keywords:
            if keyword in token_counts:
                # Higher weight for exact matches
                tf = token_counts[keyword] / len(tokens)
                # Simple IDF approximation (keywords are important)
                idf = 2.0
                score += tf * idf
        
        # Normalize by number of keywords
        return score / len(keywords) if keywords else 0.0
    
    def pattern_match_score(self, text: str, patterns: List[str]) -> float:
        """Calculate pattern matching score"""
        text_lower = text.lower()
        max_score = 0.0
        
        for pattern in patterns:
            if pattern in text_lower:
                # Exact phrase match gets high score
                max_score = max(max_score, 1.0)
            else:
                # Partial word match
                pattern_words = pattern.split()
                text_words = text_lower.split()
                matches = sum(1 for pw in pattern_words if pw in text_words)
                if pattern_words:
                    score = matches / len(pattern_words)
                    max_score = max(max_score, score)
        
        return max_score
    
    def classify_intent(self, text: str) -> Tuple[str, float]:
        """
        Classify intent from text
        
        Returns:
            Tuple of (intent_name, confidence_score)
        """
        tokens = self.tokenize(text)
        
        if not tokens:
            return "unknown", 0.0
        
        # Score each intent
        scores = {}
        
        for intent_name, intent_data in self.intents.items():
            # Pattern matching score
            pattern_score = self.pattern_match_score(text, intent_data.get("patterns", []))
            
            # Keyword TF-IDF score
            keyword_score = self.calculate_tfidf_score(tokens, intent_data.get("keywords", []))
            
            # Combined score (weighted average)
            combined_score = (pattern_score * 0.7) + (keyword_score * 0.3)
            
            scores[intent_name] = combined_score
        
        # Get best intent
        if scores:
            best_intent = max(scores, key=scores.get)
            best_score = scores[best_intent]
            
            # Check threshold
            threshold = self.intents[best_intent].get("confidence_threshold", 0.5)
            
            if best_score >= threshold:
                return best_intent, best_score
        
        return "general", 0.5
    
    def extract_entities(self, text: str, intent: str) -> Dict[str, str]:
        """
        Extract entities from text based on intent
        
        Returns:
            Dictionary of entity_type: entity_value
        """
        entities = {}
        
        # Research intent - extract topic
        if intent == "research":
            # Remove research keywords to get topic
            topic = text.lower()
            for keyword in ["research", "look up", "find information about", "search for", 
                          "tell me about", "what is", "what are"]:
                topic = topic.replace(keyword, "")
            topic = topic.strip()
            if topic:
                entities["topic"] = topic
        
        # Extract numbers
        numbers = re.findall(r'\b\d+\b', text)
        if numbers:
            entities["numbers"] = numbers
        
        # Extract dates (simple patterns)
        date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
        dates = re.findall(date_pattern, text)
        if dates:
            entities["dates"] = dates
        
        return entities
    
    def process(self, text: str) -> Dict:
        """
        Process text through NLU pipeline
        
        Returns:
            Dictionary with intent, entities, confidence, tokens
        """
        # Classify intent
        intent, confidence = self.classify_intent(text)
        
        # Extract entities
        entities = self.extract_entities(text, intent)
        
        # Tokenize
        tokens = self.tokenize(text)
        
        # Update vocabulary
        self.vocabulary.update(tokens)
        
        result = {
            "text": text,
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "tokens": tokens
        }
        
        logger.debug(f"NLU Result: intent={intent}, confidence={confidence:.2f}")
        
        return result
    
    def learn_pattern(self, text: str, intent: str):
        """Learn new pattern for an intent"""
        if intent not in self.intents:
            self.intents[intent] = {
                "patterns": [],
                "keywords": [],
                "confidence_threshold": 0.6
            }
        
        # Add pattern if not exists
        text_lower = text.lower()
        if text_lower not in self.intents[intent]["patterns"]:
            self.intents[intent]["patterns"].append(text_lower)
            
            # Extract keywords
            tokens = self.tokenize(text)
            for token in tokens:
                if token not in self.intents[intent]["keywords"]:
                    self.intents[intent]["keywords"].append(token)
            
            self.save_intents()
            logger.info(f"Learned new pattern for intent: {intent}")
