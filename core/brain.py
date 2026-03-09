"""
JARVIS AI - Central Intelligence Core
The brain that coordinates all subsystems and manages conversations
"""
from typing import Optional, Dict, Any, List

from core.memory_system import MemorySystem
from core.learning_engine import LearningEngine
from modules.research_engine import ResearchEngine
from utils.logger import logger
from config.config import config

class Brain:
    """
    Central intelligence coordinator for JARVIS
    Manages conversation, decision-making, and subsystem coordination
    """
    
    def __init__(self):
        """Initialize the brain and all subsystems"""
        logger.info("Initializing JARVIS Brain...")
        
        # Initialize AI model (remote if configured, else local)
        self.ai_model, self.ai_mode = self._initialize_ai_model()
        
        # Initialize subsystems
        self.memory = MemorySystem()
        self.learning = LearningEngine(self.memory.database)
        self.research = ResearchEngine()
        
        # System prompt for personality (used for context)
        self.personality_context = self._create_personality_context()
        
        logger.info(f"JARVIS Brain initialized successfully ({self.ai_mode.upper()} AI MODE)")

    def _initialize_ai_model(self):
        """
        Initialize AI model with remote-first fallback strategy.
        """
        ai_data_dir = config.DATA_DIR / "ai"
        ai_data_dir.mkdir(exist_ok=True)

        if config.USE_REMOTE_LLM:
            try:
                from ai.remote_ai_model import RemoteAIModel

                logger.info("Attempting remote AI model initialization...")
                return RemoteAIModel(), "remote"
            except Exception as error:
                logger.warning(f"Remote AI unavailable, falling back to local model: {error}")

        from ai.local_ai_model import LocalAIModel

        return LocalAIModel(ai_data_dir), "local"
    
    def _create_personality_context(self) -> str:
        """Create personality context for AI"""
        user_name = config.USER_NAME
        personality = config.PERSONALITY
        
        context = f"""JARVIS Personality Context:
- You are JARVIS, an advanced AI assistant
- User name: {user_name}
- Style: {personality.get('style', 'professional')}
- Always be helpful, accurate, and efficient
- Learn from every interaction
"""
        return context
    
    def process(self, user_input: str, intent: Optional[str] = None) -> str:
        """
        Process user input and generate response
        
        Args:
            user_input: User's message
            intent: Optional detected intent
            
        Returns:
            Assistant's response
        """
        try:
            # Add to short-term memory
            self.memory.add_to_short_term("user", user_input)
            
            # Record interaction for learning
            self.learning.record_interaction(user_input, intent)
            
            # Prepare context for AI
            context = {
                "user_name": config.USER_NAME,
                "conversation_history": self.memory.get_context_string(5)
            }
            
            # Get response from selected AI model
            logger.info(f"Processing: {user_input[:50]}...")
            response = self.ai_model.process(user_input, context)
            
            # Add to short-term memory
            self.memory.add_to_short_term("assistant", response)
            
            # Save to long-term memory
            self.memory.add_to_long_term(user_input, response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing input: {e}")
            return f"I apologize, {config.USER_NAME}. I encountered an error: {str(e)}"
    

    
    def execute_research(self, topic: str, deep: bool = False) -> Dict:
        """
        Execute research on a topic
        
        Args:
            topic: Topic to research
            deep: Whether to perform deep research
            
        Returns:
            Research results
        """
        logger.info(f"Executing research: {topic}")
        
        # Perform research
        results = self.research.research_topic(topic, deep=deep)
        
        # Store in knowledge base
        if results.get("summary"):
            self.memory.add_knowledge(
                topic=topic,
                content=results["summary"],
                source="web_research",
                keywords=results.get("keywords", [])
            )
            
            # Learn topic preference
            self.learning.learn_topic_preference(topic, engagement_level=3)
        
        return results
    
    def format_research_response(self, results: Dict) -> str:
        """
        Format research results into a response
        
        Args:
            results: Research results
            
        Returns:
            Formatted response string
        """
        topic = results.get("topic", "Unknown")
        summary = results.get("summary", "No information found")
        sources = results.get("sources", [])
        
        response = f"I've researched {topic} for you, {config.USER_NAME}.\n\n"
        response += f"{summary}\n\n"
        
        if sources:
            response += "**Sources:**\n"
            for idx, source in enumerate(sources[:5], 1):
                response += f"{idx}. [{source['title']}]({source['url']})\n"
        
        response += f"\n*I've stored this information in my knowledge base for future reference.*"
        
        return response
    
    def recall_knowledge(self, query: str) -> Optional[str]:
        """
        Recall knowledge from knowledge base
        
        Args:
            query: Search query
            
        Returns:
            Knowledge if found
        """
        results = self.memory.search_knowledge(query, limit=3)
        
        if not results:
            return None
        
        # Format results
        response = f"I found this in my knowledge base:\n\n"
        for idx, item in enumerate(results, 1):
            topic = item.get("topic", "Unknown")
            content = item.get("content", "")
            response += f"{idx}. **{topic}**\n{content[:200]}...\n\n"
        
        return response
    
    def get_status(self) -> Dict:
        """Get system status"""
        session_summary = self.memory.get_session_summary()
        insights = self.learning.get_interaction_insights()
        ai_stats = self.ai_model.get_stats()
        
        return {
            "session": session_summary,
            "learning_insights": insights,
            "memory_nodes": len(self.memory.knowledge_graph.nodes),
            "ai_model": ai_stats,
            "status": "operational"
        }
    
    def close(self):
        """Shutdown brain and save state"""
        logger.info("Shutting down JARVIS Brain...")
        self.ai_model.close()
        self.learning.close()
        self.memory.close()
        logger.info("JARVIS Brain shutdown complete")
