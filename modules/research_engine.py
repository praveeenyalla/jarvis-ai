"""
JARVIS AI - Research Engine
Autonomous research capabilities with web search and content extraction
"""
import re
import requests
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

from utils.logger import logger
from utils.utils import clean_text, truncate_text, extract_keywords
from config.config import config

class ResearchEngine:
    """
    Research engine for autonomous information gathering
    """
    
    def __init__(self):
        """Initialize research engine"""
        logger.info("Initializing Research Engine")
        self.search_engine = config.SEARCH_ENGINE
        self.max_results = config.MAX_SEARCH_RESULTS
    
    def search_web(self, query: str, num_results: Optional[int] = None) -> List[Dict]:
        """
        Search the web for information
        
        Args:
            query: Search query
            num_results: Number of results (default from config)
            
        Returns:
            List of search results with title, url, snippet
        """
        num_results = num_results or self.max_results
        results = []
        
        try:
            logger.info(f"Searching web for: {query}")
            
            if self.search_engine == "duckduckgo":
                results = self._search_duckduckgo(query, num_results)
            else:
                logger.warning(f"Unsupported search engine: {self.search_engine}")
                results = self._search_duckduckgo(query, num_results)
            
            logger.info(f"Found {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error during web search: {e}")
            return []
    
    def _search_duckduckgo(self, query: str, num_results: int) -> List[Dict]:
        """Search using DuckDuckGo"""
        try:
            ddgs = DDGS()
            search_results = ddgs.text(query, max_results=num_results)
            
            results = []
            for result in search_results:
                results.append({
                    "title": result.get("title", ""),
                    "url": result.get("href", ""),
                    "snippet": result.get("body", "")
                })
            
            return results
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {e}")
            return []
    
    def extract_content(self, url: str) -> Optional[str]:
        """
        Extract main content from URL
        
        Args:
            url: URL to extract from
            
        Returns:
            Extracted text content
        """
        try:
            logger.info(f"Extracting content from: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Limit length
            if len(text) > 5000:
                text = text[:5000] + "..."
            
            return clean_text(text)
            
        except Exception as e:
            logger.error(f"Error extracting content: {e}")
            return None
    
    def research_topic(self, topic: str, deep: bool = False) -> Dict:
        """
        Conduct research on a topic
        
        Args:
            topic: Topic to research
            deep: Whether to perform deep research (extract full content)
            
        Returns:
            Research results with summary and sources
        """
        logger.info(f"Researching topic: {topic}")
        
        # Search for information
        search_results = self.search_web(topic)
        
        if not search_results:
            return {
                "topic": topic,
                "summary": "No information found.",
                "sources": [],
                "keywords": []
            }
        
        # Compile information
        summary_parts = []
        sources = []
        
        for idx, result in enumerate(search_results, 1):
            title = result.get("title", "")
            url = result.get("url", "")
            snippet = result.get("snippet", "")
            
            summary_parts.append(f"{idx}. **{title}**\n{snippet}")
            sources.append({"title": title, "url": url})
            
            # Deep research: extract full content from top results
            if deep and idx <= 2:
                content = self.extract_content(url)
                if content:
                    summary_parts.append(f"\n**Detailed content from {title}:**\n{truncate_text(content, 1000)}")
        
        # Create summary
        full_summary = "\n\n".join(summary_parts)
        
        # Extract keywords from all snippets
        all_text = topic + " " + " ".join([r.get("snippet", "") for r in search_results])
        keywords = extract_keywords(all_text, max_keywords=10)
        
        research_result = {
            "topic": topic,
            "summary": full_summary,
            "sources": sources,
            "keywords": keywords,
            "num_sources": len(sources)
        }
        
        logger.info(f"Research completed: {len(sources)} sources, {len(keywords)} keywords")
        
        return research_result
    
    def summarize_text(self, text: str, max_length: int = 500) -> str:
        """
        Summarize text (simple extractive approach)
        
        Args:
            text: Text to summarize
            max_length: Maximum summary length
            
        Returns:
            Summary text
        """
        # Simple extractive summarization
        # Take first few sentences that fit within max_length
        
        sentences = re.split(r'[.!?]+', text)
        summary = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            if len(summary) + len(sentence) < max_length:
                summary += sentence + ". "
            else:
                break
        
        return summary.strip()
    
    def get_quick_answer(self, question: str) -> Optional[str]:
        """
        Get quick answer to a question from web search
        
        Args:
            question: Question to answer
            
        Returns:
            Quick answer if found
        """
        results = self.search_web(question, num_results=3)
        
        if not results:
            return None
        
        # Combine top snippets
        snippets = [r.get("snippet", "") for r in results[:2]]
        answer = " ".join(snippets)
        
        return clean_text(answer) if answer else None
