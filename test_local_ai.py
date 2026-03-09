"""
JARVIS AI - Quick Test Script
Test the independent local AI capabilities
"""

def test_local_ai():
    """Test local AI components"""
    print("Testing JARVIS Local AI Components...\n")
    
    # Test 1: Import all AI modules
    print("1. Testing imports...")
    try:
        from ai.local_nlu import CustomNLU
        from ai.local_lm import LocalLanguageModel
        from ai.response_generator import ResponseGenerator
        from ai.self_learning import SelfLearningModule
        from ai.local_ai_model import LocalAIModel
        print("   ✓ All AI modules imported successfully\n")
    except Exception as e:
        print(f"   ✗ Import failed: {e}\n")
        return
    
    # Test 2: Initialize AI Model
    print("2. Initializing Local AI Model...")
    try:
        from pathlib import Path
        data_dir = Path("data/ai")
        data_dir.mkdir(parents=True, exist_ok=True)
        
        ai = LocalAIModel(data_dir)
        print("   ✓ AI Model initialized\n")
    except Exception as e:
        print(f"   ✗ Initialization failed: {e}\n")
        return
    
    # Test 3: NLU Processing
    print("3. Testing NLU...")
    try:
        result = ai.nlu.process("research quantum computing")
        print(f"   Input: 'research quantum computing'")
        print(f"   Intent: {result['intent']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"   Entities: {result['entities']}")
        print("   ✓ NLU working\n")
    except Exception as e:
        print(f"   ✗ NLU failed: {e}\n")
    
    # Test 4: Response Generation
    print("4. Testing Response Generation...")
    try:
        response = ai.process("hello", {"user_name": "Sir"})
        print(f"   Input: 'hello'")
        print(f"   Response: {response}")
        print("   ✓ Response generation working\n")
    except Exception as e:
        print(f"   ✗ Response generation failed: {e}\n")
    
    # Test 5: Learning
    print("5. Testing Learning...")
    try:
        ai.learn_pattern("what's the weather", "weather_query")
        print("   ✓ Pattern learning working\n")
    except Exception as e:
        print(f"   ✗ Learning failed: {e}\n")
    
    # Test 6: Statistics
    print("6. Getting AI Statistics...")
    try:
        stats = ai.get_stats()
        print(f"   Vocabulary size: {stats['vocabulary_size']}")
        print(f"   Total words learned: {stats['total_words_learned']}")
        print(f"   Intents known: {stats['intents_known']}")
        print("   ✓ Statistics working\n")
    except Exception as e:
        print(f"   ✗ Statistics failed: {e}\n")
    
    # Test 7: Conversation Test
    print("7. Testing Full Conversation...")
    try:
        test_inputs = [
            "hello",
            "thank you",
            "goodbye"
        ]
        
        for text in test_inputs:
            response = ai.process(text)
            print(f"   You: {text}")
            print(f"   AI: {response}")
        
        print("\n   ✓ Conversation working\n")
    except Exception as e:
        print(f"   ✗ Conversation failed: {e}\n")
    
    # Save state
    ai.save_state()
    
    print("=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print("\nLocal AI is ready to use!")
    print("Run: python jarvis.py")

if __name__ == "__main__":
    test_local_ai()
