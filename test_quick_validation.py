"""
Quick test of the 5-level validation system
"""
import asyncio
import json
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.orchestrator import ValidationOrchestrator
from src.llm_service import LLMService

async def test_validation():
    """Test the validation system"""
    
    print("Testing 5-Level Validation System")
    print("=" * 40)
    
    # Configuration
    config = {
        "validation": {"confidence_threshold": 0.7},
        "domain": {"confidence_threshold": 0.7},
        "llm": {
            "provider": "ollama",
            "model": "llama3.2:3b",
            "url": "http://localhost:11434"
        }
    }
    
    # Initialize
    llm_service = LLMService(config["llm"])
    orchestrator = ValidationOrchestrator(llm_service, config)
    
    # Test data
    test_data = {
        "email": "test@example.com",
        "age": "25",
        "amount": "1250.75"
    }
    
    print(f"Input: {json.dumps(test_data, indent=2)}")
    
    try:
        result = await orchestrator.validate(test_data)
        
        print(f"\nResult:")
        print(f"Passed: {result.passed}")
        print(f"Domain: {result.domain} (confidence: {result.domain_confidence:.2f})")
        print(f"Execution time: {result.execution_time_ms:.1f}ms")
        print(f"Cache hit: {result.cache_hit}")
        
        print(f"\nLevels:")
        for level in result.levels:
            status = "PASS" if level.passed else "FAIL"
            print(f"  Level {level.level}: {level.name} - {status}")
            if level.errors:
                for error in level.errors:
                    print(f"    Error: {error}")
        
        if result.coerced_data:
            print(f"\nCoerced data:")
            for field, value in result.coerced_data.items():
                if str(value) != str(test_data.get(field)):
                    print(f"  {field}: '{test_data.get(field)}' -> {value} ({type(value).__name__})")
        
        print(f"\nSUCCESS: 5-level validation completed")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_validation())
    exit(0 if success else 1)