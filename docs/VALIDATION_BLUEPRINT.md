# Validation Blueprint Specification

## Blueprint vs Executable Code

### ❌ What LLM Must Never Generate
```python
# DANGEROUS: Executable code
{
    "validators": {
        "age": "lambda x: x > 0",           # ❌ Executable code
        "email": "re.match(r'^[^@]+@[^@]+', x)" # ❌ Dynamic execution
    }
}
```

### ✅ What LLM Should Generate (Abstract Intent)
```python
# SAFE: Validation intent only
{
    "field_constraints": {
        "age": {
            "type": "integer",
            "constraints": ["positive", "required"],
            "business_rules": ["must_be_adult"]
        },
        "email": {
            "type": "email",
            "constraints": ["required", "email_format"]
        }
    }
}
```

## Blueprint Structure

### Field Constraints
```json
{
  "field_constraints": {
    "field_name": {
      "type": "semantic_type",           // email, currency, integer, etc.
      "constraints": ["constraint_list"], // required, positive, email_format
      "business_rules": ["rule_list"],   // must_be_adult, valid_currency
      "domain_context": "domain_name"    // finance, ecommerce, hr
    }
  },
  "global_constraints": {
    "required_fields": ["field_list"],
    "cross_field_rules": ["relationship_list"]
  }
}
```

## Controlled Vocabulary

### Semantic Types
```python
ALLOWED_TYPES = [
    "integer", "number", "string", "boolean", "date", "timestamp",
    "email", "phone", "url", "currency", "percentage", "identifier"
]
```

### Constraint Types
```python
ALLOWED_CONSTRAINTS = [
    "required", "optional", "positive", "non_negative",
    "email_format", "phone_format", "url_format", "date_format",
    "min_length", "max_length", "unique"
]
```

### Business Rules
```python
ALLOWED_BUSINESS_RULES = [
    "must_be_adult", "valid_currency", "business_hours",
    "future_date", "past_date", "working_day"
]
```

## Example Blueprints

### E-commerce Blueprint
```json
{
  "field_constraints": {
    "product_id": {
      "type": "identifier",
      "constraints": ["required", "unique"],
      "domain_context": "ecommerce"
    },
    "price": {
      "type": "currency",
      "constraints": ["required", "positive"],
      "business_rules": ["valid_currency"],
      "domain_context": "ecommerce"
    },
    "quantity": {
      "type": "integer",
      "constraints": ["required", "positive"],
      "domain_context": "ecommerce"
    }
  },
  "global_constraints": {
    "required_fields": ["product_id", "price", "quantity"]
  }
}
```

### Finance Blueprint
```json
{
  "field_constraints": {
    "transaction_id": {
      "type": "identifier",
      "constraints": ["required", "unique"],
      "domain_context": "finance"
    },
    "amount": {
      "type": "currency",
      "constraints": ["required", "positive"],
      "business_rules": ["valid_currency"],
      "domain_context": "finance"
    },
    "currency": {
      "type": "string",
      "constraints": ["required"],
      "business_rules": ["valid_currency"],
      "domain_context": "finance"
    }
  },
  "global_constraints": {
    "required_fields": ["transaction_id", "amount", "currency"]
  }
}
```

## Blueprint Compilation

### Safe Compilation Process
```python
class BlueprintCompiler:
    def compile_blueprint(self, blueprint: Dict) -> List[Validator]:
        validators = []
        
        for field, spec in blueprint["field_constraints"].items():
            # Map semantic type to validator
            if spec["type"] == "email":
                validators.append(EmailValidator(field))
            elif spec["type"] == "currency":
                validators.append(CurrencyValidator(field))
            elif spec["type"] == "integer":
                validators.append(IntegerValidator(field))
            
            # Add constraint validators
            for constraint in spec["constraints"]:
                if constraint == "required":
                    validators.append(RequiredValidator(field))
                elif constraint == "positive":
                    validators.append(PositiveValidator(field))
        
        return validators
```

## Security Guarantees

### LLM Output Constraints
1. **No executable code** - Only declarative intent
2. **Finite vocabulary** - Constrained to known types and constraints
3. **Abstract descriptions** - No implementation details
4. **Intent only** - Describes "what" to validate, not "how"

### Compilation Safety
1. **Deterministic mapping** - Same blueprint → same validators
2. **Vocabulary validation** - Unknown constraints rejected
3. **No dynamic execution** - Pre-built validator functions only
4. **Audit trail** - Blueprint → validator mapping logged

This ensures **LLM never generates executable code** while maintaining validation expressiveness through abstract intent blueprints.