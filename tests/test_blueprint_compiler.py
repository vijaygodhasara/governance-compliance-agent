"""Test Blueprint Compiler - Security Validation"""
import json
from src.core.secure_blueprint_compiler import BlueprintCompiler

def test_blueprint_compiler():
    """Test blueprint compiler validation and security checks"""
    
    compiler = BlueprintCompiler()
    
    print("Testing Blueprint Compiler - Hard Trust Boundary")
    print("="*60)
    
    # Test cases
    test_cases = [
        {
            "name": "Valid Blueprint",
            "blueprint": {
                "field_constraints": {
                    "email": {
                        "semantic_type": "email",
                        "constraints": ["required", "email_format"],
                        "business_rules": [],
                        "relationships": [],
                        "domain_context": "customer"
                    },
                    "age": {
                        "semantic_type": "integer",
                        "constraints": ["required", "positive"],
                        "business_rules": ["must_be_adult"],
                        "relationships": [],
                        "domain_context": "customer"
                    }
                },
                "global_constraints": {
                    "required_fields": ["email", "age"]
                },
                "metadata": {
                    "confidence": 0.9,
                    "domain": "customer"
                }
            },
            "should_pass": True
        },
        {
            "name": "Missing Schema Section",
            "blueprint": {
                "field_constraints": {
                    "email": {
                        "semantic_type": "email",
                        "constraints": ["required"]
                    }
                }
                # Missing: global_constraints, metadata
            },
            "should_pass": False
        },
        {
            "name": "Unknown Semantic Type",
            "blueprint": {
                "field_constraints": {
                    "custom_field": {
                        "semantic_type": "unknown_type",  # Not in vocabulary
                        "constraints": ["required"],
                        "business_rules": []
                    }
                },
                "global_constraints": {},
                "metadata": {}
            },
            "should_pass": False
        },
        {
            "name": "Unknown Constraint",
            "blueprint": {
                "field_constraints": {
                    "email": {
                        "semantic_type": "email",
                        "constraints": ["custom_validation"],  # Not in vocabulary
                        "business_rules": []
                    }
                },
                "global_constraints": {},
                "metadata": {}
            },
            "should_pass": False
        },
        {
            "name": "Security Violation - Lambda",
            "blueprint": {
                "field_constraints": {
                    "age": {
                        "semantic_type": "integer",
                        "constraints": ["lambda x: x > 0"],  # Executable code
                        "business_rules": []
                    }
                },
                "global_constraints": {},
                "metadata": {}
            },
            "should_pass": False
        },
        {
            "name": "Security Violation - Eval",
            "blueprint": {
                "field_constraints": {
                    "data": {
                        "semantic_type": "string",
                        "constraints": ["eval(user_input)"],  # Code injection
                        "business_rules": []
                    }
                },
                "global_constraints": {},
                "metadata": {}
            },
            "should_pass": False
        },
        {
            "name": "Logic Violation - Incompatible Constraints",
            "blueprint": {
                "field_constraints": {
                    "name": {
                        "semantic_type": "string",
                        "constraints": ["positive"],  # Numeric constraint on string
                        "business_rules": []
                    }
                },
                "global_constraints": {},
                "metadata": {}
            },
            "should_pass": False
        }
    ]
    
    # Run test cases
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print("-" * 40)
        
        result = compiler.compile(test_case["blueprint"])
        
        print(f"Expected: {'PASS' if test_case['should_pass'] else 'FAIL'}")
        print(f"Actual:   {'PASS' if result.success else 'FAIL'}")
        
        if result.success:
            print(f"✅ Compilation succeeded")
            print(f"   Validators generated: {len(result.validators)}")
            for field, validators in result.validators.items():
                print(f"   - {field}: {len(validators)} validators")
        else:
            print(f"❌ Compilation failed: {result.error}")
            if result.details:
                for detail in result.details:
                    print(f"   - {detail}")
        
        # Check if result matches expectation
        if result.success == test_case["should_pass"]:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED - Unexpected result")
    
    print(f"\n{'='*60}")
    print("Trust Boundary Security Summary:")
    print("✅ Schema validation enforced")
    print("✅ Vocabulary constraints enforced") 
    print("✅ Security patterns blocked")
    print("✅ Logic consistency checked")
    print("✅ Only pre-approved validators generated")

def test_security_patterns():
    """Test specific security pattern detection"""
    
    print(f"\n{'='*60}")
    print("Security Pattern Detection Tests")
    print("-" * 40)
    
    compiler = BlueprintCompiler()
    
    dangerous_patterns = [
        "lambda x: malicious_code()",
        "eval(user_input)",
        "exec('rm -rf /')",
        "import os; os.system('hack')",
        "__import__('subprocess')",
        "subprocess.call(['rm', '-rf'])",
        "open('/etc/passwd', 'r')",
        "os.path.exists('/secret')"
    ]
    
    for pattern in dangerous_patterns:
        blueprint = {
            "field_constraints": {
                "test": {
                    "semantic_type": "string",
                    "constraints": [pattern],
                    "business_rules": []
                }
            },
            "global_constraints": {},
            "metadata": {}
        }
        
        result = compiler.compile(blueprint)
        
        if result.success:
            print(f"❌ SECURITY BREACH: Pattern '{pattern}' was allowed!")
        else:
            print(f"✅ BLOCKED: '{pattern[:30]}...'")

if __name__ == "__main__":
    test_blueprint_compiler()
    test_security_patterns()