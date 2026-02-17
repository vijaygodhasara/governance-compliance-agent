"""Test Deterministic Validation Execution"""
from src.engines.deterministic_executor import (
    DeterministicValidationExecutor, 
    DeterministicValidators
)

def test_deterministic_execution():
    """Test deterministic validation with type coercion"""
    
    executor = DeterministicValidationExecutor()
    validators = DeterministicValidators()
    
    print("Testing Deterministic Validation Execution")
    print("="*60)
    
    # Test cases with various coercion scenarios
    test_cases = [
        {
            "name": "Successful Type Coercion",
            "data": {
                "age": "25",           # String → Integer
                "salary": "50000.50",  # String → Number
                "active": "true",      # String → Boolean
                "email": "USER@EXAMPLE.COM"  # String → Lowercase
            },
            "validators": {
                "age": [validators.integer_validator, validators.positive_validator],
                "salary": [validators.number_validator, validators.positive_validator],
                "active": [validators.boolean_validator],
                "email": [validators.email_validator, validators.required_validator]
            }
        },
        {
            "name": "Type Coercion Failures",
            "data": {
                "age": "abc",          # Invalid integer
                "salary": "-1000",     # Negative number
                "active": "maybe",     # Invalid boolean
                "email": "invalid"     # Invalid email
            },
            "validators": {
                "age": [validators.integer_validator],
                "salary": [validators.number_validator, validators.positive_validator],
                "active": [validators.boolean_validator],
                "email": [validators.email_validator]
            }
        },
        {
            "name": "Mixed Success and Failure",
            "data": {
                "user_id": "12345",    # Valid integer
                "score": "85.5",       # Valid number
                "verified": "false",   # Valid boolean
                "contact": ""          # Required field missing
            },
            "validators": {
                "user_id": [validators.integer_validator, validators.positive_validator],
                "score": [validators.number_validator],
                "verified": [validators.boolean_validator],
                "contact": [validators.required_validator]
            }
        }
    ]
    
    # Run test cases
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print("-" * 40)
        
        # Execute validation
        result = executor.execute(test_case["data"], test_case["validators"])
        
        print(f"Overall Result: {'✅ PASSED' if result.passed else '❌ FAILED'}")
        print(f"Execution Time: {result.execution_time_ms:.2f}ms")
        
        # Show field-by-field results
        print(f"\nField Results:")
        for field, field_result in result.field_results.items():
            status = "✅" if field_result.valid else "❌"
            print(f"  {status} {field}:")
            print(f"    Original: {field_result.original_value} ({type(field_result.original_value).__name__})")
            
            if field_result.coerced_value is not None:
                print(f"    Coerced:  {field_result.coerced_value} ({type(field_result.coerced_value).__name__})")
            
            # Show coercion details
            if field_result.coercion_applied:
                print(f"    Coercions:")
                for coercion in field_result.coercion_applied:
                    print(f"      {coercion.from_type} → {coercion.to_type} via {coercion.validator}")
            
            # Show errors
            if field_result.errors:
                print(f"    Errors: {field_result.errors}")
        
        # Show coerced data summary
        if result.coerced_data:
            print(f"\nCoerced Data Summary:")
            for field, value in result.coerced_data.items():
                print(f"  {field}: {value} ({type(value).__name__})")
        
        # Show errors summary
        if result.errors:
            print(f"\nErrors Summary:")
            for error in result.errors:
                print(f"  - {error}")
        
        print("\n" + "="*60)

def test_repeatability():
    """Test that same input produces same output"""
    
    print("\nTesting Repeatability Guarantee")
    print("-" * 40)
    
    executor = DeterministicValidationExecutor()
    validators = DeterministicValidators()
    
    # Same test data and validators
    test_data = {
        "age": "25",
        "email": "test@example.com",
        "active": "true"
    }
    
    test_validators = {
        "age": [validators.integer_validator, validators.positive_validator],
        "email": [validators.email_validator],
        "active": [validators.boolean_validator]
    }
    
    # Run validation multiple times
    results = []
    for i in range(3):
        result = executor.execute(test_data, test_validators)
        results.append(result)
    
    # Check consistency
    print("Repeatability Test Results:")
    
    # Compare results
    first_result = results[0]
    all_consistent = True
    
    for i, result in enumerate(results[1:], 2):
        consistent = (
            result.passed == first_result.passed and
            len(result.errors) == len(first_result.errors) and
            len(result.coerced_data) == len(first_result.coerced_data)
        )
        
        print(f"  Run {i} vs Run 1: {'✅ Consistent' if consistent else '❌ Inconsistent'}")
        if not consistent:
            all_consistent = False
    
    print(f"\nOverall Repeatability: {'✅ GUARANTEED' if all_consistent else '❌ FAILED'}")
    
    # Show detailed comparison
    print(f"\nDetailed Results (All runs should be identical):")
    for i, result in enumerate(results, 1):
        print(f"  Run {i}: Passed={result.passed}, Errors={len(result.errors)}, Coerced={len(result.coerced_data)}")

def test_coercion_rules():
    """Test explicit type coercion rules"""
    
    print(f"\nTesting Explicit Type Coercion Rules")
    print("-" * 40)
    
    executor = DeterministicValidationExecutor()
    validators = DeterministicValidators()
    
    # Test specific coercion scenarios
    coercion_tests = [
        {
            "description": "String to Integer",
            "inputs": ["123", "-456", "0"],
            "validator": validators.integer_validator,
            "expected_types": [int, int, int]
        },
        {
            "description": "String to Number", 
            "inputs": ["123.45", "-67.89", "0.0"],
            "validator": validators.number_validator,
            "expected_types": [float, float, float]
        },
        {
            "description": "String to Boolean",
            "inputs": ["true", "false", "1", "0"],
            "validator": validators.boolean_validator,
            "expected_types": [bool, bool, bool, bool]
        }
    ]
    
    for test in coercion_tests:
        print(f"\n{test['description']}:")
        
        for i, input_val in enumerate(test["inputs"]):
            result = test["validator"](input_val)
            
            if result["valid"]:
                coerced_val = result["coerced_value"]
                expected_type = test["expected_types"][i]
                type_match = isinstance(coerced_val, expected_type)
                
                print(f"  '{input_val}' → {coerced_val} ({type(coerced_val).__name__}) {'✅' if type_match else '❌'}")
            else:
                print(f"  '{input_val}' → FAILED: {result['error']}")

if __name__ == "__main__":
    test_deterministic_execution()
    test_repeatability()
    test_coercion_rules()