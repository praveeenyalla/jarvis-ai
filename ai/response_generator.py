"""
JARVIS AI - Response Generator
Multi-strategy response generation system
"""
import random
import json
from typing import Dict, List, Optional
from pathlib import Path

from utils.logger import logger
from ai.local_lm import LocalLanguageModel

class ResponseGenerator:
    """
    Generate responses using multiple strategies:
    - Template-based (primary)
    - Markov chain generation (creative)
    - Rule-based (factual)
    """
    
    def __init__(self, data_dir: Path, language_model: LocalLanguageModel):
        """Initialize response generator"""
        self.data_dir = data_dir
        self.lm = language_model
        
        # Response templates
        self.templates = {}
        self.load_templates()
        
        # Response history for learning
        self.response_history = []
        
        logger.info("Response Generator initialized")
    
    def load_templates(self):
        """Load response templates"""
        template_file = self.data_dir / "response_templates.json"
        
        if template_file.exists():
            with open(template_file, 'r', encoding='utf-8') as f:
                self.templates = json.load(f)
            logger.info(f"Loaded templates for {len(self.templates)} intents")
        else:
            # Default templates
            self.templates = {
                "greet": [
                    "Good day, {user_name}. How may I assist you today?",
                    "Hello, {user_name}. At your service.",
                    "Greetings, {user_name}. What can I do for you?",
                    "Good {time_of_day}, {user_name}. How may I help?"
                ],
                "farewell": [
                    "Goodbye, {user_name}. Until next time.",
                    "Farewell, {user_name}. I'll be here when you need me.",
                    "Until we speak again, {user_name}.",
                    "Signing off, {user_name}. Take care."
                ],
                "status": [
                    "All systems operational, {user_name}. Ready to assist.",
                    "Status: Fully functional. How may I help you?",
                    "All subsystems nominal, {user_name}. At your service.",
                    "I am operating at full capacity, {user_name}."
                ],
                "help": [
                    "I can assist with research, information recall, task automation, and general conversation. What would you like help with?",
                    "My capabilities include: researching topics, answering questions, managing tasks, and learning from our interactions. How may I assist?",
                    "I'm here to help with research, knowledge management, and various tasks. What do you need, {user_name}?"
                ],
                "thank": [
                    "You're welcome, {user_name}.",
                    "My pleasure, {user_name}.",
                    "Always happy to assist, {user_name}.",
                    "At your service, {user_name}."
                ],
                "research_start": [
                    "Researching {topic} for you, {user_name}...",
                    "I'll look into {topic} right away.",
                    "Conducting research on {topic}.",
                    "Let me search for information about {topic}."
                ],
                "research_complete": [
                    "I've completed the research on {topic}, {user_name}. {summary}",
                    "Here's what I found about {topic}: {summary}",
                    "Research on {topic} complete. {summary}",
                    "{user_name}, I've gathered information on {topic}. {summary}"
                ],
                "unknown": [
                    "I'm not quite sure what you mean, {user_name}. Could you rephrase that?",
                    "I don't fully understand. Could you provide more details?",
                    "I'm still learning that, {user_name}. Could you explain differently?",
                    "That's beyond my current knowledge. Can you clarify?"
                ],
                "general": [
                    "I understand, {user_name}.",
                    "Noted.",
                    "I see.",
                    "Understood, {user_name}."
                ]
            }
            self.save_templates()
    
    def save_templates(self):
        """Save templates to file"""
        template_file = self.data_dir / "response_templates.json"
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(self.templates, f, indent=2)
    
    def fill_template(self, template: str, context: Dict) -> str:
        """
        Fill template with context variables
        
        Args:
            template: Template string with {variables}
            context: Dictionary of variable values
            
        Returns:
            Filled template
        """
        result = template
        
        # Fill in variables
        for key, value in context.items():
            placeholder = "{" + key + "}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        
        return result
    
    def generate_template_response(self, intent: str, context: Dict) -> Optional[str]:
        """
        Generate response from templates
        
        Args:
            intent: Intent name
            context: Context variables
            
        Returns:
            Generated response or None
        """
        if intent not in self.templates:
            return None
        
        # Select random template
        templates = self.templates[intent]
        template = random.choice(templates)
        
        # Fill template
        response = self.fill_template(template, context)
        
        return response
    
    def generate_markov_response(self, seed_words: List[str], max_length: int = 15) -> str:
        """
        Generate creative response using Markov chain
        
        Args:
            seed_words: Starting words
            max_length: Maximum response length
            
        Returns:
            Generated response
        """
        if not seed_words:
            seed_words = ["I"]
        
        response = self.lm.generate_text(seed_words, max_length, temperature=0.7)
        
        # Capitalize first letter
        if response:
            response = response[0].upper() + response[1:]
        
        return response
    
    def generate_rule_based_response(self, question: str, knowledge_base: Dict) -> Optional[str]:
        """
        Generate rule-based factual response
        
        Args:
            question: User question
            knowledge_base: Knowledge base to search
            
        Returns:
            Factual answer or None
        """
        # Simple keyword matching in knowledge base
        question_lower = question.lower()
        
        for topic, content in knowledge_base.items():
            if topic.lower() in question_lower:
                return f"Based on what I know: {content[:200]}"
        
        return None
    
    def generate(self, intent: str, context: Dict, 
                strategy: str = "auto", knowledge_base: Optional[Dict] = None) -> str:
        """
        Generate response using specified strategy
        
        Args:
            intent: Detected intent
            context: Context variables
            strategy: "template", "markov", "rule", or "auto"
            knowledge_base: Optional knowledge base for rule-based
            
        Returns:
            Generated response
        """
        # Auto strategy selection
        if strategy == "auto":
            # Use template for known intents (70%)
            if intent in self.templates and random.random() < 0.7:
                strategy = "template"
            # Use Markov for general conversation (20%)
            elif intent == "general" and random.random() < 0.2:
                strategy = "markov"
            # Default to template
            else:
                strategy = "template"
        
        # Generate based on strategy
        response = None
        
        if strategy == "template":
            response = self.generate_template_response(intent, context)
        
        elif strategy == "markov" and context.get("tokens"):
            # Use last few words as seed
            seed = context["tokens"][-2:] if len(context["tokens"]) > 1 else context["tokens"]
            response = self.generate_markov_response(seed)
        
        elif strategy == "rule" and knowledge_base:
            response = self.generate_rule_based_response(context.get("text", ""), knowledge_base)
        
        # Fallback to default template
        if not response:
            response = self.generate_template_response(intent, context) or \
                      f"I understand, {context.get('user_name', 'Sir')}."
        
        # Record response
        self.response_history.append({
            "intent": intent,
            "strategy": strategy,
            "response": response
        })
        
        return response
    
    def learn_template(self, intent: str, template: str):
        """Learn new response template"""
        if intent not in self.templates:
            self.templates[intent] = []
        
        if template not in self.templates[intent]:
            self.templates[intent].append(template)
            self.save_templates()
            logger.info(f"Learned new template for intent: {intent}")
    
    def get_time_of_day(self) -> str:
        """Get current time of day"""
        from datetime import datetime
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"
