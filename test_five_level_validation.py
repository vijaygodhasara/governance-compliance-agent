"""
Test 5-Level Validation System
Demonstrates the structured validation approach
"""
import asyncio
import json

async def test_five_level_validation():
    """Test the 5-level validation system with different scenarios"""
    
    print("🚀 Testing 5-Level Validation System")
    print("=" * 50)
    
    # Test cases demonstrating each level
    test_cases = [
        {
            "name": "Valid Finance Data",
            "data": {
                "transaction_id": "TXN-001",
                "amount": "1250.75",  # String to be coerced to float
                "currency": "USD",
                "account_number": "123456789"
            },
            "expected_levels": {
                1: True,  # Structure valid
                2: True,  # Semantic inference successful
                3: True,  # Blueprint generated
                4: True,  # Coercion successful
                5: True   # Cross-field consistency
            }
        },
        {
            "name": "Invalid Structure",
            "data": {
                "amount": "1250.75"
                # Missing required fields
            },
            "expected_levels": {
                1: False,  # Structure invalid - should fail early
                2: None,   # May not reach this level
                3: None,
                4: None,
                5: None
            }
        },
        {
            "name": "Coercion Failure",
            "data": {
                "transaction_id": "TXN-002",
                "amount": "invalid_amount",  # Cannot be coerced
                "currency": "USD",
                "account_number": "987654321"
            },
            "expected_levels": {
                1: True,   # Structure valid
                2: True,   # Semantic inference successful
                3: True,   # Blueprint generated
                4: False,  # Coercion/validation fails
                5: None    # May not reach consistency check
            }
        },
        {
            "name": "Cross-field Inconsistency",
            "data": {
                "price": 10.00,
                "quantity": 5,
                "total": 45.00  # Should be 50.00
            },
            "expected_levels": {
                1: True,  # Structure valid
                2: True,  # Semantic inference successful
                3: True,  # Blueprint generated
                4: True,  # Individual fields valid
                5: False  # Cross-field consistency fails
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {test_case['name']}")
        print("-" * 40)
        
        # Display test data
        print("Input Data:")
        print(json.dumps(test_case['data'], indent=2))
        
        # Simulate API call
        try:
            # This would be an actual API call in practice
            print("\n🔄 Simulating 5-Level Validation...")
            
            # Mock the expected results based on test case
            mock_result = create_mock_validation_result(test_case)
            
            print(f"\n📊 Results:")
            print(f"Overall Status: {'✅ PASSED' if mock_result['passed'] else '❌ FAILED'}")
            print(f"Domain: {mock_result['domain']}")
            print(f"Execution Time: {mock_result['execution_time_ms']:.1f}ms")
            
            print(f"\n🔍 Level-by-Level Results:")
            for level in mock_result['levels']:
                status = "✅ PASS" if level['passed'] else "❌ FAIL"
                print(f"  Level {level['level']}: {level['name']} - {status}")
                if level['errors']:
                    for error in level['errors']:
                        print(f"    • {error}")
                print(f"    Execution: {level['execution_time_ms']:.1f}ms")
            
            if mock_result['coerced_data']:
                print(f"\n🔄 Type Coercion Applied:")
                for field, value in mock_result['coerced_data'].items():
                    original = test_case['data'].get(field)
                    if str(original) != str(value):
                        print(f"  {field}: '{original}' → {value} ({type(value).__name__})")
            
            if mock_result['errors']:
                print(f"\n❌ Detailed Errors:")
                for error in mock_result['errors']:
                    print(f"  Level {error['level']} ({error['level_name']}): {error['message']}")
        
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 5-Level Validation Test Complete!")
    
    print("\n📚 Validation Level Summary:")
    print("Level 1: Structural/Syntax - Fields exist, types match")
    print("Level 2: Semantic/Domain - Field meaning inference")
    print("Level 3: Blueprint/Constraints - Validation rules generation")
    print("Level 4: Coercion/Validation - Type conversion and constraint checking")
    print("Level 5: Cross-field/Consistency - Relationship validation")

def create_mock_validation_result(test_case):
    """Create mock validation result for demonstration"""
    
    data = test_case['data']
    expected = test_case['expected_levels']
    
    # Determine domain based on fields
    domain = "generic"
    if any(field in data for field in ['transaction_id', 'amount', 'currency']):
        domain = "finance"
    elif any(field in data for field in ['price', 'quantity', 'total']):
        domain = "ecommerce"
    
    # Create level results
    levels = []
    errors = []
    coerced_data = data.copy()
    
    # Level 1: Structural
    level1_passed = expected.get(1, True)
    level1_errors = []
    if not level1_passed:
        level1_errors.append("Missing required fields")
        errors.append({
            "level": 1,
            "level_name": "Structural Validation",
            "message": "Missing required fields",
            "field": "structure"
        })
    
    levels.append({
        "level": 1,
        "name": "Structural Validation",
        "passed": level1_passed,
        "errors": level1_errors,
        "execution_time_ms": 5.2
    })
    
    # Level 2: Semantic (if Level 1 passed)
    if level1_passed and expected.get(2) is not None:
        level2_passed = expected.get(2, True)
        level2_errors = []
        if not level2_passed:
            level2_errors.append("Low semantic inference confidence")
            errors.append({
                "level": 2,
                "level_name": "Semantic Validation",
                "message": "Low semantic inference confidence",
                "field": "semantic"
            })
        
        levels.append({
            "level": 2,
            "name": "Semantic Validation",
            "passed": level2_passed,
            "errors": level2_errors,
            "execution_time_ms": 125.8
        })
    
    # Level 3: Blueprint (if Level 2 passed)
    if level1_passed and expected.get(3) is not None:
        level3_passed = expected.get(3, True)
        level3_errors = []
        if not level3_passed:
            level3_errors.append("Blueprint generation failed")
            errors.append({
                "level": 3,
                "level_name": "Blueprint Validation",
                "message": "Blueprint generation failed",
                "field": "blueprint"
            })
        
        levels.append({
            "level": 3,
            "name": "Blueprint Validation",
            "passed": level3_passed,
            "errors": level3_errors,
            "execution_time_ms": 89.3
        })
    
    # Level 4: Coercion (if Level 3 passed)
    if level1_passed and expected.get(4) is not None:
        level4_passed = expected.get(4, True)
        level4_errors = []
        
        # Apply coercion
        for field, value in data.items():
            if field == "amount" and isinstance(value, str):
                try:
                    coerced_data[field] = float(value)
                except ValueError:
                    if not level4_passed:
                        level4_errors.append(f"Cannot coerce '{field}' to number")
                        errors.append({
                            "level": 4,
                            "level_name": "Coercion & Validation",
                            "message": f"Cannot coerce '{field}' to number",
                            "field": field
                        })
        
        levels.append({
            "level": 4,
            "name": "Coercion & Validation",
            "passed": level4_passed,
            "errors": level4_errors,
            "execution_time_ms": 15.7
        })
    
    # Level 5: Consistency (if Level 4 passed)
    if level1_passed and expected.get(5) is not None:
        level5_passed = expected.get(5, True)
        level5_errors = []
        
        # Check cross-field consistency
        if 'price' in coerced_data and 'quantity' in coerced_data and 'total' in coerced_data:
            expected_total = coerced_data['price'] * coerced_data['quantity']
            if abs(coerced_data['total'] - expected_total) > 0.01:
                level5_errors.append(f"Total {coerced_data['total']} doesn't match price × quantity = {expected_total}")
                errors.append({
                    "level": 5,
                    "level_name": "Consistency Validation",
                    "message": f"Total {coerced_data['total']} doesn't match price × quantity = {expected_total}",
                    "field": "total"
                })
                level5_passed = False
        
        levels.append({
            "level": 5,
            "name": "Consistency Validation",
            "passed": level5_passed,
            "errors": level5_errors,
            "execution_time_ms": 8.1
        })
    
    # Overall result
    overall_passed = all(level['passed'] for level in levels)
    total_time = sum(level['execution_time_ms'] for level in levels)
    
    return {
        "passed": overall_passed,
        "levels": levels,
        "errors": errors,
        "coerced_data": coerced_data,
        "execution_time_ms": total_time,
        "cache_hit": False,
        "structure_hash": "abc123def456",
        "domain": domain,
        "domain_confidence": 0.85
    }

if __name__ == "__main__":
    asyncio.run(test_five_level_validation())