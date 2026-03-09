"""
JARVIS AI - Local AI Model
Independent AI model coordinator - no external APIs
"""
from pathlib import Path
from typing import Dict, Optional

from ai.local_nlu import CustomNLU
from ai.local_lm import LocalLanguageModel
from ai.response_generator import ResponseGenerator
from ai.self_learning import SelfLearningModule
from utils.logger import logger
from config.config import config

class LocalAIModel:
    """
    Local AI model that coordinates all AI components
    Completely independent - no external APIs
    """
    
    def __init__(self, data_dir: Path):
        """Initialize local AI model"""
        logger.info("Initializing Local AI Model...")
        
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.nlu = CustomNLU(data_dir)
        self.lm = LocalLanguageModel(data_dir, n=3)
        self.response_gen = ResponseGenerator(data_dir, self.lm)
        self.learner = SelfLearningModule(data_dir)
        
        # Training corpus for initial learning
        self._initial_training()
        
        logger.info("Local AI Model initialized successfully")
    
    def _initial_training(self):
        """Initial training with basic corpus"""
        # Train language model with basic sentences
        training_sentences = [
            "Hello, how can I help you today?",
            "I am JARVIS, your AI assistant.",
            "I can research topics, answer questions, and learn from our conversations.",
            "What would you like to know?",
            "I'm here to assist you with various tasks.",
            "Research is one of my primary capabilities.",
            "I remember all our previous conversations.",
            "My knowledge grows with every interaction.",
            "How may I be of service?",
            "I understand your request.",
            "Let me search for that information.",
            "I have found the following information.",
            "Please provide more details.",
            "That is an interesting question.",
            "I will analyze that for you.",
            "Based on my knowledge, here is what I know.",
            "I am continuously learning and improving.",
            "Your feedback helps me become better.",
            "I store all information for future reference.",
            "Thank you for the opportunity to assist."
        ]
        
        for sentence in training_sentences:
            self.lm.train(sentence)
        
        # Save initial model
        self.lm.save_model()
        
        logger.info("Initial training complete")
    
    def process(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Process user input and generate response
        
        Args:
            user_input: User's message
            context: Optional context (user_name, etc.)
            
        Returns:
            Generated response
        """
        # Set default context
        if context is None:
            context = {}
        
        context.setdefault("user_name", config.USER_NAME)
        context.setdefault("time_of_day", self.response_gen.get_time_of_day())
        
        try:
            # NLU processing
            nlu_result = self.nlu.process(user_input)
            
            intent = nlu_result["intent"]
            confidence = nlu_result["confidence"]
            entities = nlu_result["entities"]
            tokens = nlu_result["tokens"]
            
            # Merge entities into context
            context.update(entities)
            context["text"] = user_input
            context["tokens"] = tokens
            context["intent"] = intent
            context["confidence"] = confidence
            
            # Generate response
            response = self.response_gen.generate(
                intent=intent,
                context=context,
                strategy="auto"
            )
            
            # Train language model on this interaction
            self.lm.train(user_input)
            self.lm.train(response)
            
            # Record for learning
            strategy = "template"  # Default
            self.learner.record_interaction(
                user_input, intent, confidence, response, strategy
            )
            
            # Learn from successful interaction if high confidence
            if confidence > 0.8:
                self.learner.learn_from_success(user_input, intent, response)
            
            # Periodic save
            if self.learner.interaction_count % 10 == 0:
                self.save_state()
            
            # Check if retraining needed
            if self.learner.should_retrain():
                logger.info("Retraining recommended - saving current state")
                self.save_state()
            
            return response
            
        except Exception as e:
            logger.error(f"Error in local AI processing: {e}")
            return f"I apologize, {context.get('user_name', 'Sir')}. I encountered an error processing that."
    
    def learn_pattern(self, user_input: str, correct_intent: str):
        """
        Manually teach a pattern
        
        Args:
            user_input: Input text
            correct_intent: Correct intent for this input
        """
        self.nlu.learn_pattern(user_input, correct_intent)
        logger.info(f"Learned: '{user_input}' -> {correct_intent}")
    
    def learn_response(self, intent: str, response_template: str):
        """
        Manually teach a response
        
        Args:
            intent: Intent name
            response_template: Response template
        """
        self.response_gen.learn_template(intent, response_template)
        logger.info(f"Learned response for {intent}")
    
    def get_stats(self) -> Dict:
        """Get AI model statistics"""
        return {
            "vocabulary_size": len(self.lm.vocabulary),
            "total_words_learned": self.lm.total_words,
            "intents_known": len(self.nlu.intents),
            "learning_stats": self.learner.get_learning_stats()
        }
    
    def save_state(self):
        """Save all AI components"""
        self.nlu.save_intents()
        self.lm.save_model()
        self.response_gen.save_templates()
        self.learner.save_learning_data()
        logger.debug("AI state saved")
    
    def close(self):
        """Save state before shutdown"""
        self.save_state()
        logger.info("Local AI Model closed")
