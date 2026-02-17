"""Deterministic Validation Executor - Code-only data access"""
from typing import Dict, Any, List, Callable, Optional
from dataclasses import dataclass
import time
import re

@dataclass
class CoercionInfo:
    """Tracks type coercion performed"""
    from_type: str
    to_type: str
    from_value: Any
    to_value: Any
    validator: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_type": self.from_type,
            "to_type": self.to_type,
            "from_value": self.from_value,
            "to_value": self.to_value,
            "validator": self.validator
        }

@dataclass
class ValidationError:
    """Structured validation error"""
    field_path: str
    error_type: str
    error_message: str
    original_value: Any
    expected_type: Optional[str] = None
    constraint_violated: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "field": self.field_path,
            "type": self.error_type,
            "message": self.error_message,
            "value": self.original_value,
            "expected_type": self.expected_type,
            "constraint": self.constraint_violated
        }

@dataclass
class FieldResult:
    """Result of validating a single field"""
    field_path: str
    original_value: Any
    valid: bool
    errors: List[str]
    warnings: List[str]
    coercion_applied: List[CoercionInfo]
    coerced_value: Any = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "valid": self.valid,
            "original_value": self.original_value,
            "coerced_value": self.coerced_value,
            "errors": self.errors,
            "warnings": self.warnings,
            "coercion_applied": [c.to_dict() for c in self.coercion_applied]
        }

@dataclass
class ValidationResult:
    """Complete validation result"""
    passed: bool
    field_results: Dict[str, FieldResult]
    coerced_data: Dict[str, Any]
    errors: List[str]
    warnings: List[str]
    execution_time_ms: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "field_results": {k: v.to_dict() for k, v in self.field_results.items()},
            "coerced_data": self.coerced_data,
            "errors": self.errors,
            "warnings": self.warnings,
            "execution_time_ms": self.execution_time_ms
        }

class DeterministicValidationExecutor:
    """Deterministic validation execution - code only inspects raw data"""
    
    def __init__(self):
        self.error_types = {
            "TYPE_MISMATCH": "Value cannot be converted to expected type",
            "CONSTRAINT_VIOLATION": "Value violates field constraint", 
            "BUSINESS_RULE_VIOLATION": "Value violates business rule",
            "FORMAT_ERROR": "Value format is invalid",
            "REQUIRED_FIELD_MISSING": "Required field is missing or null",
            "RANGE_ERROR": "Value is outside allowed range"
        }
        
        self.coercion_rules = self._build_coercion_rules()
    
    def execute(self, raw_data: Dict[str, Any], 
                validators: Dict[str, List[Callable]]) -> ValidationResult:
        """Execute validation with deterministic results"""
        
        execution_start = time.time()
        field_results = {}
        coerced_data = {}
        errors = []
        warnings = []
        
        # Process each field with its validators
        for field_path, field_validators in validators.items():
            field_value = self._extract_field_value(raw_data, field_path)
            
            field_result = self._validate_field(
                field_path, field_value, field_validators
            )
            
            field_results[field_path] = field_result
            
            if field_result.valid:
                if field_result.coerced_value is not None:
                    coerced_data[field_path] = field_result.coerced_value
            else:
                errors.extend(field_result.errors)
                warnings.extend(field_result.warnings)
        
        return ValidationResult(
            passed=len(errors) == 0,
            field_results=field_results,
            coerced_data=coerced_data,
            errors=errors,
            warnings=warnings,
            execution_time_ms=(time.time() - execution_start) * 1000
        )
    
    def _validate_field(self, field_path: str, field_value: Any, 
                       validators: List[Callable]) -> FieldResult:
        """Validate single field with explicit coercion tracking"""
        
        result = FieldResult(
            field_path=field_path,
            original_value=field_value,
            valid=True,
            errors=[],
            warnings=[],
            coercion_applied=[]
        )
        
        current_value = field_value
        
        # Apply validators in deterministic sequence
        for validator in validators:
            try:
                validation_output = validator(current_value)
                
                if isinstance(validation_output, dict):
                    if not validation_output.get("valid", True):
                        result.valid = False
                        result.errors.append(
                            self._format_error(field_path, validation_output)
                        )
                    
                    # Handle explicit type coercion
                    if "coerced_value" in validation_output:
                        coercion_info = CoercionInfo(
                            from_type=type(current_value).__name__,
                            to_type=type(validation_output["coerced_value"]).__name__,
                            from_value=current_value,
                            to_value=validation_output["coerced_value"],
                            validator=getattr(validator, '__name__', 'unknown_validator')
                        )
                        result.coercion_applied.append(coercion_info)
                        current_value = validation_output["coerced_value"]
                        result.coerced_value = current_value
                
                elif not validation_output:
                    result.valid = False
                    result.errors.append(f"{field_path}: Validation failed")
                    
            except Exception as e:
                result.valid = False
                result.errors.append(f"{field_path}: Validator error - {str(e)}")
        
        return result
    
    def _extract_field_value(self, data: Dict[str, Any], field_path: str) -> Any:
        """Extract field value from nested data structure"""
        try:
            value = data
            for part in field_path.split('.'):
                if '[' in part and ']' in part:
                    # Handle array access like "items[0]"
                    field_name = part.split('[')[0]
                    index = int(part.split('[')[1].split(']')[0])
                    if isinstance(value, dict) and field_name in value:
                        array_value = value[field_name]
                        if isinstance(array_value, list) and len(array_value) > index:
                            value = array_value[index]
                        else:
                            return None
                    else:
                        return None
                elif isinstance(value, dict):
                    value = value.get(part)
                else:
                    return None
            return value
        except:
            return None
    
    def _format_error(self, field_path: str, validation_output: Dict[str, Any]) -> str:
        """Format validation error message consistently"""
        error_msg = validation_output.get("error", "Validation failed")
        return f"{field_path}: {error_msg}"
    
    def _build_coercion_rules(self) -> Dict[str, Dict[str, Any]]:
        """Build explicit type coercion rules"""
        return {
            "string_to_integer": {
                "pattern": r"^-?\d+$",
                "transform": lambda x: int(x),
                "examples": [("123", 123), ("-456", -456), ("0", 0)],
                "failures": ["abc", "12.5", "", "1.0"]
            },
            "string_to_number": {
                "pattern": r"^-?\d+\.?\d*$",
                "transform": lambda x: float(x),
                "examples": [("123", 123.0), ("12.5", 12.5), ("-45.67", -45.67)],
                "failures": ["abc", "12.5.6", ""]
            },
            "string_to_boolean": {
                "true_values": ["true", "1", "yes", "on", "enabled"],
                "false_values": ["false", "0", "no", "off", "disabled"],
                "case_insensitive": True,
                "failures": ["maybe", "2", ""]
            },
            "string_to_currency": {
                "patterns": [
                    r"^\$?(\d+\.?\d*)$",      # $123.45 or 123.45
                    r"^(\d+\.?\d*)\s*USD$",   # 123.45 USD
                    r"^€(\d+\.?\d*)$"         # €123.45
                ],
                "transform": lambda x: self._parse_currency(x),
                "examples": [("$123.45", 123.45), ("123.45", 123.45), ("€50.00", 50.00)]
            }
        }
    
    def _parse_currency(self, value: str) -> float:
        """Parse currency string to float"""
        # Remove currency symbols and whitespace
        cleaned = re.sub(r'[^\d.-]', '', value)
        return float(cleaned)

# Pre-built deterministic validators
class DeterministicValidators:
    """Collection of deterministic validator functions"""
    
    @staticmethod
    def integer_validator(value: Any) -> Dict[str, Any]:
        """Validate and coerce to integer"""
        if isinstance(value, int):
            return {"valid": True, "coerced_value": value}
        if isinstance(value, str) and re.match(r"^-?\d+$", value):
            return {"valid": True, "coerced_value": int(value)}
        if isinstance(value, float) and value.is_integer():
            return {"valid": True, "coerced_value": int(value)}
        return {"valid": False, "error": "Cannot convert to integer"}
    
    @staticmethod
    def number_validator(value: Any) -> Dict[str, Any]:
        """Validate and coerce to number"""
        if isinstance(value, (int, float)):
            return {"valid": True, "coerced_value": float(value)}
        if isinstance(value, str):
            try:
                return {"valid": True, "coerced_value": float(value)}
            except ValueError:
                pass
        return {"valid": False, "error": "Cannot convert to number"}
    
    @staticmethod
    def email_validator(value: Any) -> Dict[str, Any]:
        """Validate email format"""
        if not isinstance(value, str):
            return {"valid": False, "error": "Email must be string"}
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(pattern, value):
            return {"valid": True, "coerced_value": value.lower()}
        return {"valid": False, "error": "Invalid email format"}
    
    @staticmethod
    def positive_validator(value: Any) -> Dict[str, Any]:
        """Validate positive number"""
        try:
            num = float(value) if isinstance(value, str) else value
            if isinstance(num, (int, float)) and num > 0:
                return {"valid": True, "coerced_value": num}
        except (ValueError, TypeError):
            pass
        return {"valid": False, "error": "Must be positive number"}
    
    @staticmethod
    def required_validator(value: Any) -> Dict[str, Any]:
        """Validate required field"""
        if value is not None and str(value).strip() != "":
            return {"valid": True, "coerced_value": value}
        return {"valid": False, "error": "Field is required"}
    
    @staticmethod
    def boolean_validator(value: Any) -> Dict[str, Any]:
        """Validate and coerce to boolean"""
        if isinstance(value, bool):
            return {"valid": True, "coerced_value": value}
        
        if isinstance(value, str):
            lower_val = value.lower()
            if lower_val in ["true", "1", "yes", "on", "enabled"]:
                return {"valid": True, "coerced_value": True}
            elif lower_val in ["false", "0", "no", "off", "disabled"]:
                return {"valid": True, "coerced_value": False}
        
        return {"valid": False, "error": "Cannot convert to boolean"}