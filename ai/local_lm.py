"""
JARVIS AI - Local Language Model
N-gram model and Markov chain text generation built from scratch
"""
import random
import json
from collections import defaultdict, Counter
from typing import List, Dict, Optional
from pathlib import Path

from utils.logger import logger

class LocalLanguageModel:
    """
    Local language model using n-grams and Markov chains
    Built from scratch without external libraries
    """
    
    def __init__(self, data_dir: Path, n: int = 3):
        """
        Initialize language model
        
        Args:
            data_dir: Directory for model data
            n: N-gram size (default trigrams)
        """
        self.data_dir = data_dir
        self.n = n
        
        # N-gram models
        self.unigrams = Counter()
        self.bigrams = defaultdict(Counter)
        self.trigrams = defaultdict(Counter)
        
        # Markov chain
        self.markov_chain = defaultdict(list)
        
        # Vocabulary
        self.vocabulary = set()
        self.total_words = 0
        
        # Load existing model
        self.load_model()
        
        logger.info(f"Local Language Model initialized (n={n})")
    
    def tokenize(self, text: str) -> List[str]:
        """Simple word tokenization"""
        import re
        return re.findall(r'\b\w+\b', text.lower())
    
    def train(self, text: str):
        """
        Train model on text
        
        Args:
            text: Training text
        """
        tokens = self.tokenize(text)
        
        if len(tokens) < 2:
            return
        
        # Update vocabulary
        self.vocabulary.update(tokens)
        self.total_words += len(tokens)
        
        # Build unigrams
        for token in tokens:
            self.unigrams[token] += 1
        
        # Build bigrams
        for i in range(len(tokens) - 1):
            self.bigrams[tokens[i]][tokens[i + 1]] += 1
            # Markov chain
            self.markov_chain[tokens[i]].append(tokens[i + 1])
        
        # Build trigrams
        for i in range(len(tokens) - 2):
            context = (tokens[i], tokens[i + 1])
            self.trigrams[context][tokens[i + 2]] += 1
    
    def get_next_word_probabilities(self, context: tuple) -> Dict[str, float]:
        """
        Get probability distribution for next word given context
        
        Args:
            context: Tuple of previous words
            
        Returns:
            Dictionary of word: probability
        """
        if len(context) == 2 and context in self.trigrams:
            # Use trigram
            words = self.trigrams[context]
        elif len(context) == 1 and context[0] in self.bigrams:
            # Use bigram
            words = self.bigrams[context[0]]
        else:
            # Fallback to unigrams
            words = self.unigrams
        
        if not words:
            return {}
        
        # Calculate probabilities
        total = sum(words.values())
        probabilities = {word: count / total for word, count in words.items()}
        
        return probabilities
    
    def generate_next_word(self, context: tuple, temperature: float = 1.0) -> Optional[str]:
        """
        Generate next word using learned probabilities
        
        Args:
            context: Previous words
            temperature: Randomness (higher = more random)
            
        Returns:
            Next word or None
        """
        probabilities = self.get_next_word_probabilities(context)
        
        if not probabilities:
            return None
        
        # Apply temperature
        if temperature != 1.0:
            # Adjust probabilities
            words = list(probabilities.keys())
            probs = [p ** (1 / temperature) for p in probabilities.values()]
            # Normalize
            total = sum(probs)
            probs = [p / total for p in probs]
        else:
            words = list(probabilities.keys())
            probs = list(probabilities.values())
        
        # Sample word
        return random.choices(words, weights=probs, k=1)[0]
    
    def generate_text(self, seed_words: List[str], max_length: int = 20, 
                     temperature: float = 0.8) -> str:
        """
        Generate text using Markov chain
        
        Args:
            seed_words: Starting words
            max_length: Maximum words to generate
            temperature: Randomness control
            
        Returns:
            Generated text
        """
        if not seed_words:
            # Random start
            if self.unigrams:
                seed_words = [random.choice(list(self.unigrams.keys()))]
            else:
                return ""
        
        result = list(seed_words)
        
        for _ in range(max_length):
            # Get context
            if len(result) >= 2:
                context = (result[-2], result[-1])
            elif len(result) == 1:
                context = (result[-1],)
            else:
                break
            
            # Generate next word
            next_word = self.generate_next_word(context, temperature)
            
            if next_word is None:
                break
            
            result.append(next_word)
            
            # Stop at sentence end
            if next_word in ['.', '!', '?']:
                break
        
        return ' '.join(result)
    
    def calculate_perplexity(self, text: str) -> float:
        """
        Calculate perplexity of text (lower is better)
        
        Args:
            text: Test text
            
        Returns:
            Perplexity score
        """
        tokens = self.tokenize(text)
        
        if len(tokens) < 2:
            return float('inf')
        
        log_prob_sum = 0.0
        count = 0
        
        for i in range(len(tokens) - 1):
            word = tokens[i + 1]
            context = (tokens[i],)
            
            probs = self.get_next_word_probabilities(context)
            
            if word in probs:
                import math
                log_prob_sum += math.log(probs[word])
                count += 1
        
        if count == 0:
            return float('inf')
        
        import math
        perplexity = math.exp(-log_prob_sum / count)
        return perplexity
    
    def save_model(self):
        """Save model to disk"""
        model_file = self.data_dir / "language_model.json"
        
        # Convert to serializable format
        data = {
            "n": self.n,
            "unigrams": dict(self.unigrams),
            "bigrams": {k: dict(v) for k, v in self.bigrams.items()},
            "trigrams": {str(k): dict(v) for k, v in self.trigrams.items()},
            "markov_chain": {k: list(v) for k, v in self.markov_chain.items()},
            "vocabulary": list(self.vocabulary),
            "total_words": self.total_words
        }
        
        with open(model_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        logger.debug("Language model saved")
    
    def load_model(self):
        """Load model from disk"""
        model_file = self.data_dir / "language_model.json"
        
        if not model_file.exists():
            return
        
        try:
            with open(model_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.n = data.get("n", 3)
            self.unigrams = Counter(data.get("unigrams", {}))
            
            # Load bigrams
            self.bigrams = defaultdict(Counter)
            for k, v in data.get("bigrams", {}).items():
                self.bigrams[k] = Counter(v)
            
            # Load trigrams
            self.trigrams = defaultdict(Counter)
            for k, v in data.get("trigrams", {}).items():
                # Convert string key back to tuple
                key = eval(k) if k.startswith('(') else k
                self.trigrams[key] = Counter(v)
            
            # Load markov chain
            self.markov_chain = defaultdict(list)
            for k, v in data.get("markov_chain", {}).items():
                self.markov_chain[k] = v
            
            self.vocabulary = set(data.get("vocabulary", []))
            self.total_words = data.get("total_words", 0)
            
            logger.info(f"Language model loaded: {self.total_words} words, {len(self.vocabulary)} vocab")
            
        except Exception as e:
            logger.error(f"Error loading language model: {e}")
