"""
JARVIS AI - Self-Learning Module
Continuous learning and adaptation system
"""
import json
from collections import Counter, defaultdict
from typing import Dict, List, Optional
from pathlib import Path

from utils.logger import logger
from utils.utils import get_timestamp

class SelfLearningModule:
    """
    Self-learning system that improves JARVIS over time
    """
    
    def __init__(self, data_dir: Path):
        """Initialize self-learning module"""
        self.data_dir = data_dir
        
        # Learning metrics
        self.interaction_count = 0
        self.successful_responses = Counter()
        self.failed_patterns = []
        self.learned_patterns = {}
        self.vocabulary_growth = []
        
        # Pattern discovery
        self.pattern_frequency = Counter()
        self.unknown_intents = defaultdict(list)
        
        # Quality tracking
        self.response_ratings = []
        self.strategy_performance = Counter()
        
        # Load existing learning data
        self.load_learning_data()
        
        logger.info("Self-Learning Module initialized")
    
    def record_interaction(self, user_input: str, intent: str, confidence: float,
                          response: str, strategy: str):
        """
        Record an interaction for learning
        
        Args:
            user_input: User's input
            intent: Detected intent
            confidence: Classification confidence
            response: Generated response
            strategy: Response strategy used
        """
        self.interaction_count += 1
        
        # Record pattern
        self.pattern_frequency[user_input.lower()] += 1
        
        # Track strategy performance
        self.strategy_performance[strategy] += 1
        
        # Low confidence - potential new intent
        if confidence < 0.6:
            self.unknown_intents[intent].append({
                "input": user_input,
                "confidence": confidence,
                "timestamp": get_timestamp()
            })
    
    def record_feedback(self, interaction_id: int, rating: int, 
                       correction: Optional[str] = None):
        """
        Record user feedback
        
        Args:
            interaction_id: ID of interaction
            rating: 1-5 rating
            correction: Optional correction from user
        """
        self.response_ratings.append({
            "interaction_id": interaction_id,
            "rating": rating,
            "correction": correction,
            "timestamp": get_timestamp()
        })
        
        # Learn from corrections
        if correction and rating >= 4:
            # This was a good correction
            self.successful_responses[correction] += 1
    
    def discover_new_patterns(self, threshold: int = 3) -> List[Dict]:
        """
        Discover new patterns from frequent inputs
        
        Args:
            threshold: Minimum frequency to consider
            
        Returns:
            List of discovered patterns
        """
        new_patterns = []
        
        for pattern, frequency in self.pattern_frequency.items():
            if frequency >= threshold:
                # Check if this is a new pattern
                if pattern not in self.learned_patterns:
                    new_patterns.append({
                        "pattern": pattern,
                        "frequency": frequency,
                        "suggested_intent": self._suggest_intent(pattern)
                    })
        
        return new_patterns
    
    def _suggest_intent(self, pattern: str) -> str:
        """Suggest intent for a pattern based on keywords"""
        pattern_lower = pattern.lower()
        
        # Simple heuristics
        if any(word in pattern_lower for word in ["what", "who", "where", "when", "why", "how"]):
            return "question"
        elif any(word in pattern_lower for word in ["research", "search", "find", "look up"]):
            return "research"
        elif any(word in pattern_lower for word in ["thank", "thanks"]):
            return "thank"
        elif any(word in pattern_lower for word in ["hello", "hi", "hey"]):
            return "greet"
        else:
            return "general"
    
    def expand_vocabulary(self, new_words: List[str]):
        """
        Track vocabulary growth
        
        Args:
            new_words: Newly encountered words
        """
        if new_words:
            self.vocabulary_growth.append({
                "words": new_words,
                "count": len(new_words),
                "timestamp": get_timestamp()
            })
    
    def get_best_strategy(self) -> str:
        """
        Get best performing response strategy
        
        Returns:
            Strategy name
        """
        if not self.strategy_performance:
            return "template"
        
        return max(self.strategy_performance, key=self.strategy_performance.get)
    
    def should_retrain(self) -> bool:
        """
        Determine if model should be retrained
        
        Returns:
            True if retraining recommended
        """
        # Retrain every 100 interactions
        return self.interaction_count % 100 == 0
    
    def get_learning_stats(self) -> Dict:
        """
        Get learning statistics
        
        Returns:
            Dictionary of stats
        """
        # Calculate average rating
        avg_rating = 0.0
        if self.response_ratings:
            avg_rating = sum(r["rating"] for r in self.response_ratings) / len(self.response_ratings)
        
        # New patterns discovered
        new_patterns = self.discover_new_patterns()
        
        return {
            "total_interactions": self.interaction_count,
            "patterns_learned": len(self.learned_patterns),
            "average_rating": round(avg_rating, 2),
            "strategy_performance": dict(most_common(self.strategy_performance.items(), 5)),
            "new_patterns_discovered": len(new_patterns),
            "vocabulary_entries": sum(len(v["words"]) for v in self.vocabulary_growth)
        }
    
    def learn_from_success(self, user_input: str, intent: str, response: str):
        """
        Learn from successful interactions
        
        Args:
            user_input: Successful input pattern
            intent: Correct intent
            response: Successful response
        """
        pattern_key = f"{intent}:{user_input.lower()}"
        
        if pattern_key not in self.learned_patterns:
            self.learned_patterns[pattern_key] = {
                "input": user_input,
                "intent": intent,
                "response": response,
                "frequency": 1,
                "learned_at": get_timestamp()
            }
        else:
            self.learned_patterns[pattern_key]["frequency"] += 1
        
        logger.debug(f"Learned pattern: {pattern_key}")
    
    def save_learning_data(self):
        """Save learning data to disk"""
        learning_file = self.data_dir / "learning_data.json"
        
        data = {
            "interaction_count": self.interaction_count,
            "learned_patterns": self.learned_patterns,
            "pattern_frequency": dict(self.pattern_frequency),
            "response_ratings": self.response_ratings,
            "strategy_performance": dict(self.strategy_performance),
            "vocabulary_growth": self.vocabulary_growth
        }
        
        with open(learning_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        logger.debug("Learning data saved")
    
    def load_learning_data(self):
        """Load learning data from disk"""
        learning_file = self.data_dir / "learning_data.json"
        
        if not learning_file.exists():
            return
        
        try:
            with open(learning_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.interaction_count = data.get("interaction_count", 0)
            self.learned_patterns = data.get("learned_patterns", {})
            self.pattern_frequency = Counter(data.get("pattern_frequency", {}))
            self.response_ratings = data.get("response_ratings", [])
            self.strategy_performance = Counter(data.get("strategy_performance", {}))
            self.vocabulary_growth = data.get("vocabulary_growth", [])
            
            logger.info(f"Learning data loaded: {self.interaction_count} interactions")
            
        except Exception as e:
            logger.error(f"Error loading learning data: {e}")

def most_common(items, n):
    """Helper to get most common items"""
    return sorted(items, key=lambda x: x[1], reverse=True)[:n]
