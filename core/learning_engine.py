"""
JARVIS AI - Learning Engine
Adaptive learning and preference tracking system
"""
from typing import Dict, List, Any, Optional
from collections import Counter
import json

from utils.logger import logger
from utils.utils import get_timestamp
from data.database import Database
from config.config import config

class LearningEngine:
    """
    Learning engine for JARVIS to adapt and improve
    """
    
    def __init__(self, database: Database):
        """Initialize learning engine"""
        logger.info("Initializing Learning Engine")
        self.database = database
        self.enabled = config.LEARNING_ENABLED
        
        # Learning metrics
        self.interaction_patterns = Counter()
        self.topic_preferences = Counter()
        self.command_frequency = Counter()
        self.feedback_history = []
        
        # Load existing patterns
        self._load_patterns()
    
    def _load_patterns(self):
        """Load learned patterns from database"""
        try:
            patterns = self.database.get_preference("interaction_patterns", {})
            if patterns:
                self.interaction_patterns = Counter(patterns)
            
            topics = self.database.get_preference("topic_preferences", {})
            if topics:
                self.topic_preferences = Counter(topics)
            
            commands = self.database.get_preference("command_frequency", {})
            if commands:
                self.command_frequency = Counter(commands)
                
            logger.info("Loaded learning patterns from database")
        except Exception as e:
            logger.warning(f"Could not load patterns: {e}")
    
    def _save_patterns(self):
        """Save learned patterns to database"""
        try:
            self.database.set_preference("interaction_patterns", dict(self.interaction_patterns))
            self.database.set_preference("topic_preferences", dict(self.topic_preferences))
            self.database.set_preference("command_frequency", dict(self.command_frequency))
        except Exception as e:
            logger.error(f"Error saving patterns: {e}")
    
    def record_interaction(self, user_input: str, intent: Optional[str] = None):
        """
        Record user interaction for learning
        
        Args:
            user_input: User's input
            intent: Detected intent (if available)
        """
        if not self.enabled:
            return
        
        # Record time patterns (hour of day)
        from datetime import datetime
        hour = datetime.now().hour
        time_period = "morning" if 5 <= hour < 12 else \
                     "afternoon" if 12 <= hour < 17 else \
                     "evening" if 17 <= hour < 21 else "night"
        self.interaction_patterns[time_period] += 1
        
        # Record intent if available
        if intent:
            self.command_frequency[intent] += 1
        
        # Record input length patterns
        length_category = "short" if len(user_input) < 20 else \
                         "medium" if len(user_input) < 100 else "long"
        self.interaction_patterns[f"input_{length_category}"] += 1
        
        # Save periodically (every 10 interactions)
        total = sum(self.interaction_patterns.values())
        if total % 10 == 0:
            self._save_patterns()
    
    def learn_topic_preference(self, topic: str, engagement_level: int = 1):
        """
        Learn user's topic preferences
        
        Args:
            topic: Topic discussed
            engagement_level: Level of engagement (1-5)
        """
        if not self.enabled:
            return
        
        topic = topic.lower().strip()
        self.topic_preferences[topic] += engagement_level
        
        logger.debug(f"Learned topic preference: {topic} (level: {engagement_level})")
    
    def get_preferred_topics(self, top_n: int = 5) -> List[str]:
        """
        Get user's most preferred topics
        
        Args:
            top_n: Number of top topics to return
            
        Returns:
            List of preferred topics
        """
        return [topic for topic, count in self.topic_preferences.most_common(top_n)]
    
    def record_feedback(self, feedback_type: str, context: str, rating: Optional[int] = None):
        """
        Record user feedback for improvement
        
        Args:
            feedback_type: Type of feedback (positive, negative, correction)
            context: Context of feedback
            rating: Optional rating (1-5)
        """
        feedback = {
            "type": feedback_type,
            "context": context,
            "rating": rating,
            "timestamp": get_timestamp()
        }
        self.feedback_history.append(feedback)
        
        # Save to database
        try:
            existing = self.database.get_preference("feedback_history", [])
            existing.append(feedback)
            # Keep only last 100 feedback items
            if len(existing) > 100:
                existing = existing[-100:]
            self.database.set_preference("feedback_history", existing)
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
    
    def get_interaction_insights(self) -> Dict:
        """
        Get insights about user interaction patterns
        
        Returns:
            Dictionary of insights
        """
        total_interactions = sum(self.interaction_patterns.values())
        
        # Most active time
        time_patterns = {k: v for k, v in self.interaction_patterns.items() 
                        if k in ["morning", "afternoon", "evening", "night"]}
        most_active_time = max(time_patterns, key=time_patterns.get) if time_patterns else None
        
        # Most used commands
        top_commands = [cmd for cmd, count in self.command_frequency.most_common(5)]
        
        # Preferred topics
        top_topics = self.get_preferred_topics(5)
        
        return {
            "total_interactions": total_interactions,
            "most_active_time": most_active_time,
            "top_commands": top_commands,
            "preferred_topics": top_topics,
            "interaction_patterns": dict(self.interaction_patterns.most_common(10))
        }
    
    def personalize_response(self, base_response: str, context: Optional[Dict] = None) -> str:
        """
        Personalize response based on learned preferences
        
        Args:
            base_response: Base response to personalize
            context: Optional context information
            
        Returns:
            Personalized response
        """
        if not self.enabled:
            return base_response
        
        # Get user name preference
        user_name = self.database.get_preference("user_name", config.USER_NAME)
        
        # Get preferred response style
        style_pref = self.database.get_preference("response_style", "balanced")
        
        # Adjust response based on style
        if style_pref == "concise" and len(base_response) > 200:
            # Keep it shorter
            sentences = base_response.split('. ')
            base_response = '. '.join(sentences[:2]) + '.'
        elif style_pref == "detailed" and len(base_response) < 100:
            # Could add more detail, but we'll keep as is for now
            pass
        
        # Add personal touch based on time and patterns
        insights = self.get_interaction_insights()
        
        return base_response
    
    def suggest_actions(self, context: Optional[str] = None) -> List[str]:
        """
        Suggest actions based on learned patterns
        
        Args:
            context: Optional context
            
        Returns:
            List of suggested actions
        """
        suggestions = []
        
        # Suggest based on top commands
        top_commands = [cmd for cmd, count in self.command_frequency.most_common(3)]
        
        if "research" in top_commands:
            suggestions.append("Would you like me to research something?")
        
        if "file" in top_commands or "open" in top_commands:
            suggestions.append("I can help you with file operations")
        
        # Suggest based on preferred topics
        top_topics = self.get_preferred_topics(2)
        if top_topics:
            suggestions.append(f"I noticed you're interested in {', '.join(top_topics)}")
        
        return suggestions
    
    def close(self):
        """Save patterns before closing"""
        self._save_patterns()
        logger.info("Learning engine saved state")
