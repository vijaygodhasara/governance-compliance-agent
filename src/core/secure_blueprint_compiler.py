"""Blueprint Compiler - Hard Trust Boundary Implementation"""
from typing import Dict, Any, List, Callable, Optional
import json
import re
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ValidationResult:
    """Result of validation check"""
    valid: bool
    errors: List[str]

@dataclass 
class CompilationResult:
    """Result of blueprint compilation"""
    success: bool
    validators: Optional[Dict[str, List[Callable]]] = None
    error: Optional[str] = None
    details: Optional[List[str]] = None
    
    @classmethod
    def success_result(cls, validators: Dict[str, List[Callable]]) -> 'CompilationResult':
        return cls(success=True, validators=validators)
    
    @classmethod
    def failure_result(cls, error: str, details: List[str]) -> 'CompilationResult':
        return cls(success=False, error=error, details=details)

class BlueprintCompiler:
    """Hard trust boundary - validates and compiles blueprints"""
    
    def __init__(self):
        self.allowed_types = {
            "integer", "number", "string", "boolean", "email", "phone",
            "date", "timestamp", "currency", "url", "id", "array", "object"
        }
        
        self.allowed_constraints = {
            "required", "optional", "positive", "non_negative", "email_format",
            "phone_format", "date_format", "min_length", "max_length", "unique",
            "non_empty", "alphanumeric_only", "currency_format"
        }
        
        self.allowed_business_rules = {
            "must_be_adult", "valid_currency", "business_hours", "future_date",
            "past_date", "working_day", "within_daily_limit", "require_approval"
        }
        
        self.forbidden_patterns = [
            r"lambda\s*:",              # Lambda functions
            r"eval\s*\(",              # Eval calls
            r"exec\s*\(",              # Exec calls
            r"import\s+",              # Import statements
            r"__.*__",                 # Dunder methods
            r"subprocess",             # System calls
            r"os\.",                   # OS operations
            r"open\s*\(",             # File opening
        ]
        
        self.validator_registry = self._build_validator_registry()
    
    def compile(self, blueprint: Dict[str, Any]) -> CompilationResult:
        """Compile blueprint with strict validation - TRUST BOUNDARY"""
        
        # 1. Schema validation
        schema_result = self._validate_schema(blueprint)
        if not schema_result.valid:
            return CompilationResult.failure_result("Schema validation failed", schema_result.errors)
        
        # 2. Vocabulary validation  
        vocab_result = self._validate_vocabulary(blueprint)
        if not vocab_result.valid:
            return CompilationResult.failure_result("Vocabulary validation failed", vocab_result.errors)
        
        # 3. Security validation
        security_result = self._validate_security(blueprint)
        if not security_result.valid:
            return CompilationResult.failure_result("Security validation failed", security_result.errors)
        
        # 4. Logic validation
        logic_result = self._validate_logic(blueprint)
        if not logic_result.valid:
            return CompilationResult.failure_result("Logic validation failed", logic_result.errors)
        
        # 5. Compile to validators
        try:
            validators = self._compile_to_validators(blueprint)
            return CompilationResult.success_result(validators)
        except Exception as e:
            return CompilationResult.failure_result("Compilation failed", [str(e)])
    
    def _validate_schema(self, blueprint: Dict[str, Any]) -> ValidationResult:
        """Validate blueprint schema structure"""
        errors = []
        
        # Check required top-level sections
        required_sections = ["field_constraints", "global_constraints", "metadata"]
        for section in required_sections:
            if section not in blueprint:
                errors.append(f"Missing required section: {section}")
            elif not isinstance(blueprint[section], dict):
                errors.append(f"Section {section} must be dictionary")
        
        # Validate field constraints structure
        if "field_constraints" in blueprint:
            for field, spec in blueprint["field_constraints"].items():
                if not isinstance(spec, dict):
                    errors.append(f"Field constraint for {field} must be dictionary")
                    continue
                
                required_fields = ["semantic_type", "constraints", "business_rules"]
                for req_field in required_fields:
                    if req_field not in spec:
                        errors.append(f"Field {field} missing required field: {req_field}")
        
        return ValidationResult(len(errors) == 0, errors)
    
    def _validate_vocabulary(self, blueprint: Dict[str, Any]) -> ValidationResult:
        """Enforce vocabulary constraints - SECURITY CRITICAL"""
        errors = []
        
        for field, spec in blueprint.get("field_constraints", {}).items():
            # Check semantic type
            semantic_type = spec.get("semantic_type")
            if semantic_type not in self.allowed_types:
                errors.append(f"Unknown semantic type '{semantic_type}' for field '{field}'")
            
            # Check constraints
            for constraint in spec.get("constraints", []):
                if constraint not in self.allowed_constraints:
                    errors.append(f"Unknown constraint '{constraint}' for field '{field}'")
            
            # Check business rules
            for rule in spec.get("business_rules", []):
                if rule not in self.allowed_business_rules:
                    errors.append(f"Unknown business rule '{rule}' for field '{field}'")
        
        return ValidationResult(len(errors) == 0, errors)
    
    def _validate_security(self, blueprint: Dict[str, Any]) -> ValidationResult:
        """Check for security violations - SECURITY CRITICAL"""
        errors = []
        blueprint_str = json.dumps(blueprint)
        
        # Check for forbidden patterns
        for pattern in self.forbidden_patterns:
            if re.search(pattern, blueprint_str, re.IGNORECASE):
                errors.append(f"Forbidden pattern detected: {pattern}")
        
        # Check for suspicious content
        suspicious_keywords = ["eval", "exec", "import", "subprocess", "__"]
        for keyword in suspicious_keywords:
            if keyword in blueprint_str:
                errors.append(f"Suspicious keyword detected: {keyword}")
        
        return ValidationResult(len(errors) == 0, errors)
    
    def _validate_logic(self, blueprint: Dict[str, Any]) -> ValidationResult:
        """Validate logical consistency"""
        errors = []
        
        for field, spec in blueprint.get("field_constraints", {}).items():
            semantic_type = spec.get("semantic_type")
            constraints = spec.get("constraints", [])
            
            # Check constraint compatibility with semantic type
            if semantic_type == "string":
                numeric_constraints = {"positive", "non_negative", "currency_format"}
                invalid = set(constraints) & numeric_constraints
                if invalid:
                    errors.append(f"Numeric constraints {invalid} invalid for string field '{field}'")
            
            elif semantic_type in ["integer", "number", "currency"]:
                string_constraints = {"email_format", "phone_format", "min_length", "max_length"}
                invalid = set(constraints) & string_constraints
                if invalid:
                    errors.append(f"String constraints {invalid} invalid for numeric field '{field}'")
        
        return ValidationResult(len(errors) == 0, errors)
    
    def _compile_to_validators(self, blueprint: Dict[str, Any]) -> Dict[str, List[Callable]]:
        """Compile blueprint to executable validators - DETERMINISTIC ONLY"""
        validators = {}
        
        for field, spec in blueprint.get("field_constraints", {}).items():
            field_validators = []
            
            # Add semantic type validator
            semantic_type = spec.get("semantic_type")
            if semantic_type in self.validator_registry:
                field_validators.append(self.validator_registry[semantic_type])
            
            # Add constraint validators
            for constraint in spec.get("constraints", []):
                if constraint in self.validator_registry:
                    field_validators.append(self.validator_registry[constraint])
            
            # Add business rule validators
            for rule in spec.get("business_rules", []):
                if rule in self.validator_registry:
                    field_validators.append(self.validator_registry[rule])
            
            if field_validators:
                validators[field] = field_validators
        
        return validators
    
    def _build_validator_registry(self) -> Dict[str, Callable]:
        """Build registry of pre-approved validators - SECURITY CRITICAL"""
        return {
            # Type validators
            "integer": lambda x: self._validate_integer(x),
            "number": lambda x: self._validate_number(x),
            "string": lambda x: self._validate_string(x),
            "email": lambda x: self._validate_email(x),
            "phone": lambda x: self._validate_phone(x),
            "currency": lambda x: self._validate_currency(x),
            
            # Constraint validators
            "required": lambda x: x is not None and str(x).strip() != "",
            "positive": lambda x: self._validate_positive(x),
            "non_negative": lambda x: self._validate_non_negative(x),
            "email_format": lambda x: self._validate_email(x),
            "phone_format": lambda x: self._validate_phone(x),
            
            # Business rule validators
            "must_be_adult": lambda x: self._validate_adult_age(x)
        }
    
    def _validate_integer(self, value: Any) -> Dict[str, Any]:
        """Validate integer type"""
        if isinstance(value, int):
            return {"valid": True, "coerced_value": value}
        if isinstance(value, str) and value.isdigit():
            return {"valid": True, "coerced_value": int(value)}
        return {"valid": False, "error": "Must be integer"}
    
    def _validate_number(self, value: Any) -> Dict[str, Any]:
        """Validate number type"""
        if isinstance(value, (int, float)):
            return {"valid": True, "coerced_value": value}
        if isinstance(value, str):
            try:
                return {"valid": True, "coerced_value": float(value)}
            except ValueError:
                pass
        return {"valid": False, "error": "Must be number"}
    
    def _validate_string(self, value: Any) -> Dict[str, Any]:
        """Validate string type"""
        if isinstance(value, str):
            return {"valid": True, "coerced_value": value}
        return {"valid": False, "error": "Must be string"}
    
    def _validate_email(self, value: Any) -> Dict[str, Any]:
        """Validate email format"""
        if not isinstance(value, str):
            return {"valid": False, "error": "Email must be string"}
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(pattern, value):
            return {"valid": True, "coerced_value": value}
        return {"valid": False, "error": "Invalid email format"}
    
    def _validate_phone(self, value: Any) -> Dict[str, Any]:
        """Validate phone format"""
        if not isinstance(value, str):
            return {"valid": False, "error": "Phone must be string"}
        pattern = r'^\+[1-9]\d{8,14}$'
        if re.match(pattern, value):
            return {"valid": True, "coerced_value": value}
        return {"valid": False, "error": "Invalid phone format"}
    
    def _validate_currency(self, value: Any) -> Dict[str, Any]:
        """Validate currency format"""
        if isinstance(value, (int, float)) and value >= 0:
            return {"valid": True, "coerced_value": value}
        if isinstance(value, str):
            cleaned = re.sub(r'[^\d.-]', '', value)
            try:
                amount = float(cleaned)
                if amount >= 0:
                    return {"valid": True, "coerced_value": amount}
            except ValueError:
                pass
        return {"valid": False, "error": "Invalid currency format"}
    
    def _validate_positive(self, value: Any) -> Dict[str, Any]:
        """Validate positive number"""
        try:
            num = float(value) if isinstance(value, str) else value
            if isinstance(num, (int, float)) and num > 0:
                return {"valid": True, "coerced_value": num}
        except (ValueError, TypeError):
            pass
        return {"valid": False, "error": "Must be positive"}
    
    def _validate_non_negative(self, value: Any) -> Dict[str, Any]:
        """Validate non-negative number"""
        try:
            num = float(value) if isinstance(value, str) else value
            if isinstance(num, (int, float)) and num >= 0:
                return {"valid": True, "coerced_value": num}
        except (ValueError, TypeError):
            pass
        return {"valid": False, "error": "Must be non-negative"}
    
    def _validate_adult_age(self, value: Any) -> Dict[str, Any]:
        """Validate adult age business rule"""
        try:
            age = int(value) if isinstance(value, str) else value
            if isinstance(age, int) and age >= 18:
                return {"valid": True, "coerced_value": age}
        except (ValueError, TypeError):
            pass
        return {"valid": False, "error": "Must be 18 or older"}