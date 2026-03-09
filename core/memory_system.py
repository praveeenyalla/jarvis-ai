"""
JARVIS AI - Memory System
Multi-layered memory architecture with short-term, long-term, and knowledge graph
"""
import json
import networkx as nx
from collections import deque
from typing import List, Dict, Optional, Any
from pathlib import Path

from data.database import Database
from utils.utils import save_json, load_json, get_timestamp, generate_id
from utils.logger import logger
from config.config import config

class MemorySystem:
    """
    Multi-layered memory system for JARVIS
    - Short-term: Recent conversation context (in-memory)
    - Long-term: Persistent storage in database
    - Knowledge graph: Entity relationships and facts
    """
    
    def __init__(self):
        """Initialize memory system"""
        logger.info("Initializing Memory System")
        
        # Short-term memory (recent context)
        self.short_term = deque(maxlen=config.MAX_SHORT_TERM_MEMORY)
        
        # Long-term memory (database)
        self.database = Database(config.MEMORY_DB_PATH)
        
        # Knowledge graph
        self.knowledge_graph = nx.DiGraph()
        self.load_knowledge_graph()
        
        # Current session context
        self.session_context = {
            "started_at": get_timestamp(),
            "user_name": config.USER_NAME,
            "topics_discussed": [],
            "active_tasks": []
        }
        
        logger.info("Memory System initialized successfully")
    
    def add_to_short_term(self, role: str, content: str, metadata: Optional[Dict] = None):
        """
        Add message to short-term memory
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
            metadata: Optional metadata
        """
        memory_item = {
            "role": role,
            "content": content,
            "timestamp": get_timestamp(),
            "metadata": metadata or {}
        }
        self.short_term.append(memory_item)
        
        # Track topics
        if role == "user" and len(content) > 10:
            from utils.utils import extract_keywords
            keywords = extract_keywords(content, max_keywords=3)
            for keyword in keywords:
                if keyword not in self.session_context["topics_discussed"]:
                    self.session_context["topics_discussed"].append(keyword)
    
    def add_to_long_term(self, user_input: str, assistant_response: str, 
                        context: Optional[str] = None, metadata: Optional[Dict] = None):
        """
        Add conversation to long-term memory (database)
        
        Args:
            user_input: User's message
            assistant_response: Assistant's response
            context: Optional context information
            metadata: Optional metadata
        """
        self.database.add_conversation(user_input, assistant_response, context, metadata)
    
    def get_context(self, num_messages: int = 10) -> List[Dict]:
        """
        Get recent context from short-term memory
        
        Args:
            num_messages: Number of recent messages to retrieve
            
        Returns:
            List of recent messages
        """
        recent = list(self.short_term)[-num_messages:]
        return recent
    
    def get_context_string(self, num_messages: int = 5) -> str:
        """
        Get context as formatted string for LLM
        
        Args:
            num_messages: Number of recent messages
            
        Returns:
            Formatted context string
        """
        recent = self.get_context(num_messages)
        context_parts = []
        
        for item in recent:
            role = "User" if item["role"] == "user" else "JARVIS"
            context_parts.append(f"{role}: {item['content']}")
        
        return "\n".join(context_parts)
    
    def search_long_term(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search long-term memory
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching conversations
        """
        return self.database.get_recent_conversations(limit)
    
    def add_knowledge(self, topic: str, content: str, source: Optional[str] = None,
                     keywords: Optional[List[str]] = None):
        """
        Add knowledge to knowledge base
        
        Args:
            topic: Topic/title
            content: Knowledge content
            source: Source of knowledge
            keywords: Related keywords
        """
        # Add to database
        self.database.add_knowledge(topic, content, source, keywords)
        
        # Add to knowledge graph
        topic_id = generate_id(topic)
        self.knowledge_graph.add_node(topic_id, 
                                     topic=topic, 
                                     content=content, 
                                     source=source,
                                     timestamp=get_timestamp())
        
        # Connect keywords to topic
        if keywords:
            for keyword in keywords:
                keyword_id = generate_id(keyword)
                self.knowledge_graph.add_node(keyword_id, 
                                            type='keyword', 
                                            value=keyword)
                self.knowledge_graph.add_edge(keyword_id, topic_id, relation='related_to')
        
        self.save_knowledge_graph()
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search knowledge base
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching knowledge items
        """
        return self.database.search_knowledge(query, limit)
    
    def get_related_knowledge(self, topic: str, depth: int = 2) -> List[str]:
        """
        Get related topics from knowledge graph
        
        Args:
            topic: Starting topic
            depth: Search depth
            
        Returns:
            List of related topics
        """
        topic_id = generate_id(topic)
        
        if topic_id not in self.knowledge_graph:
            return []
        
        related = []
        try:
            # Get neighbors within depth
            for node in nx.single_source_shortest_path_length(
                self.knowledge_graph, topic_id, cutoff=depth
            ):
                if node != topic_id:
                    node_data = self.knowledge_graph.nodes[node]
                    if 'topic' in node_data:
                        related.append(node_data['topic'])
        except:
            pass
        
        return related
    
    def save_knowledge_graph(self):
        """Save knowledge graph to file"""
        try:
            graph_data = nx.node_link_data(self.knowledge_graph)
            save_json(graph_data, config.KNOWLEDGE_GRAPH_PATH)
        except Exception as e:
            logger.error(f"Error saving knowledge graph: {e}")
    
    def load_knowledge_graph(self):
        """Load knowledge graph from file"""
        try:
            graph_data = load_json(config.KNOWLEDGE_GRAPH_PATH)
            if graph_data:
                self.knowledge_graph = nx.node_link_graph(graph_data)
                logger.info(f"Loaded knowledge graph with {len(self.knowledge_graph.nodes)} nodes")
        except Exception as e:
            logger.warning(f"Could not load knowledge graph: {e}")
    
    def set_preference(self, key: str, value: Any):
        """Set user preference"""
        self.database.set_preference(key, value)
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return self.database.get_preference(key, default)
    
    def get_session_summary(self) -> Dict:
        """Get summary of current session"""
        return {
            "duration": get_timestamp(),
            "messages_count": len(self.short_term),
            "topics_discussed": self.session_context["topics_discussed"],
            "active_tasks": len(self.session_context["active_tasks"])
        }
    
    def clear_short_term(self):
        """Clear short-term memory"""
        self.short_term.clear()
        logger.info("Short-term memory cleared")
    
    def close(self):
        """Close memory system and save state"""
        self.save_knowledge_graph()
        self.database.close()
        logger.info("Memory system closed")
