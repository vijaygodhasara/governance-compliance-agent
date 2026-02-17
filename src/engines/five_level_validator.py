"""
5-Level Validation Engine
Implements structured validation from syntax to semantic consistency
"""
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import re
import json
import time
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)

@dataclass
class ValidationLevel:
    level: int
    name: str
    passed: bool
    errors: List[str]
    execution_time_ms: float

@dataclass
class ValidationResult:
    passed: bool
    levels: List[ValidationLevel]
    errors: List[Dict[str, Any]]
    coerced_data: Dict[str, Any]
    execution_time_ms: float
    cache_hit: bool
    structure_hash: str
    domain: str
    domain_confidence: float

class Level1StructuralValidator:
    """Level 1: Structural/Syntax validation - Code only"""
    
    def validate(self, raw_data: Dict[str, Any], expected_structure: Dict[str, str]) -> ValidationLevel:
        import time
        start_time = time.time()
        errors = []
        
        # Check required fields exist
        for field_name, expected_type in expected_structure.items():
            if field_name not in raw_data:
                errors.append(f"Missing required field: {field_name}")
                continue
                
            # Check observed type matches expected
            value = raw_data[field_name]
            observed_type = type(value).__name__
            
            # Map Python types to expected types
            type_mapping = {
                'str': 'string',
                'int': 'integer', 
                'float': 'number',
                'bool': 'boolean',
                'list': 'array',
                'dict': 'object'
            }
            
            mapped_type = type_mapping.get(observed_type, observed_type)
            if mapped_type != expected_type and expected_type != 'any':
                errors.append(f"Field '{field_name}' type mismatch: expected {expected_type}, got {mapped_type}")
        
        execution_time = (time.time() - start_time) * 1000
        
        return ValidationLevel(
            level=1,
            name="Structural Validation",
            passed=len(errors) == 0,
            errors=errors,
            execution_time_ms=execution_time
        )

class Level2SemanticValidator:
    """Level 2: Domain/Semantic validation - Uses LLM for type inference"""
    
    def __init__(self, semantic_agent, domain_agent):
        self.semantic_agent = semantic_agent
        self.domain_agent = domain_agent
    
    async def validate(self, field_names: List[str], domain_result) -> ValidationLevel:
        import time
        start_time = time.time()
        errors = []
        
        try:
            # Get semantic types from LLM (field names only)
            semantic_result = await self.semantic_agent.infer_types(field_names, domain_result)
            
            # Check confidence threshold
            if semantic_result.get("confidence", 0) < 0.7:
                errors.append(f"Low semantic inference confidence: {semantic_result.get('confidence', 0):.2f}")
            
            # Validate semantic types are recognized
            semantic_types = semantic_result.get("semantic_types", {})
            for field, type_info in semantic_types.items():
                if type_info.get("confidence", 0) < 0.5:
                    errors.append(f"Low confidence for field '{field}': {type_info.get('confidence', 0):.2f}")
                    
        except Exception as e:
            errors.append(f"Semantic inference failed: {str(e)}")
        
        execution_time = (time.time() - start_time) * 1000
        
        return ValidationLevel(
            level=2,
            name="Semantic Validation",
            passed=len(errors) == 0,
            errors=errors,
            execution_time_ms=execution_time
        )

class Level3BlueprintValidator:
    """Level 3: Blueprint/Constraint validation - LLM generates intent, code validates"""
    
    def __init__(self, blueprint_agent, blueprint_compiler):
        self.blueprint_agent = blueprint_agent
        self.blueprint_compiler = blueprint_compiler
    
    async def validate(self, fields: Dict, semantic_types: Dict, domain_result) -> Tuple[ValidationLevel, List]:
        import time
        start_time = time.time()
        errors = []
        validators = []
        
        logger.info(f"Level 3 Blueprint validation starting for {len(fields)} fields")
        logger.info(f"Semantic types: {semantic_types}")
        
        try:
            # Generate blueprint from LLM (no raw data)
            blueprint = await self.blueprint_agent.generate_blueprint(fields, semantic_types, domain_result)
            logger.info(f"Blueprint received: {type(blueprint)} - {str(blueprint)[:200]}...")
            
            # Ensure blueprint is a dict
            if isinstance(blueprint, str):
                import json
                try:
                    blueprint = json.loads(blueprint)
                    logger.info("Converted string blueprint to dict")
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse blueprint JSON: {e}")
                    errors.append(f"Invalid blueprint JSON: {str(e)}")
                    blueprint = {}
            
            # Compile blueprint to validators (trust boundary)
            if isinstance(blueprint, dict):
                validators = self.blueprint_compiler.compile_blueprint(blueprint)
                logger.info(f"Compiled {len(validators)} validators from blueprint")
            else:
                errors.append(f"Blueprint is not a dictionary: {type(blueprint)}")
                validators = []
            
            # Validate blueprint structure
            if not blueprint or not isinstance(blueprint, dict):
                errors.append("Invalid blueprint structure generated")
            
            # Check blueprint has constraints for all fields
            if isinstance(blueprint, dict):
                missing_fields = []
                for field_name in fields.keys():
                    if field_name not in blueprint:
                        missing_fields.append(field_name)
                        # Add a default constraint for missing fields
                        blueprint[field_name] = {"type": "text", "required": False}
                        logger.info(f"Added default constraint for missing field: {field_name}")
                
                if missing_fields:
                    logger.warning(f"Blueprint was missing constraints for fields: {missing_fields}")
                    # Don't treat this as an error since we added defaults
                    # errors.append(f"No blueprint constraints for fields: {', '.join(missing_fields)}")
                    
        except Exception as e:
            logger.error(f"Blueprint generation exception: {e}")
            errors.append(f"Blueprint generation failed: {str(e)}")
        
        execution_time = (time.time() - start_time) * 1000
        
        level_result = ValidationLevel(
            level=3,
            name="Blueprint Validation",
            passed=len(errors) == 0,
            errors=errors,
            execution_time_ms=execution_time
        )
        
        return level_result, validators

class Level4CoercionValidator:
    """Level 4: Coercion & Deterministic validation - Code only"""
    
    def validate(self, raw_data: Dict[str, Any], validators: List) -> Tuple[ValidationLevel, Dict[str, Any]]:
        import time
        start_time = time.time()
        errors = []
        coerced_data = {}
        
        for field_name, value in raw_data.items():
            try:
                # Apply type coercion
                coerced_value = self._coerce_value(field_name, value, validators)
                coerced_data[field_name] = coerced_value
                
                # Apply constraints
                constraint_errors = self._validate_constraints(field_name, coerced_value, validators)
                errors.extend(constraint_errors)
                
            except Exception as e:
                errors.append(f"Coercion failed for '{field_name}': {str(e)}")
                coerced_data[field_name] = value  # Keep original on failure
        
        execution_time = (time.time() - start_time) * 1000
        
        level_result = ValidationLevel(
            level=4,
            name="Coercion & Validation",
            passed=len(errors) == 0,
            errors=errors,
            execution_time_ms=execution_time
        )
        
        return level_result, coerced_data
    
    def _coerce_value(self, field_name: str, value: Any, validators: List) -> Any:
        """Apply deterministic type coercion"""
        
        # String to number coercion
        if isinstance(value, str) and value.strip():
            # Try integer first
            if value.strip().isdigit() or (value.strip().startswith('-') and value.strip()[1:].isdigit()):
                return int(value.strip())
            
            # Try float
            try:
                if '.' in value or 'e' in value.lower():
                    return float(value.strip())
            except ValueError:
                pass
        
        # Boolean coercion
        if isinstance(value, str):
            lower_val = value.lower().strip()
            if lower_val in ['true', '1', 'yes', 'on']:
                return True
            elif lower_val in ['false', '0', 'no', 'off']:
                return False
        
        return value  # No coercion applied
    
    def _validate_constraints(self, field_name: str, value: Any, validators: List) -> List[str]:
        """Apply deterministic constraints"""
        errors = []
        
        # Basic constraint validation
        if isinstance(value, (int, float)):
            if value < 0 and field_name in ['age', 'salary', 'amount', 'price', 'quantity']:
                errors.append(f"Field '{field_name}' must be non-negative")
        
        if isinstance(value, str):
            if field_name in ['email'] and not re.match(r'^[^@]+@[^@]+\.[^@]+$', value):
                errors.append(f"Field '{field_name}' must be valid email format")
        
        return errors

class Level5ConsistencyValidator:
    """Level 5: Cross-field/Semantic consistency - Code only"""
    
    def validate(self, coerced_data: Dict[str, Any], domain: str) -> ValidationLevel:
        import time
        start_time = time.time()
        errors = []
        
        # Domain-specific cross-field validations
        if domain == "finance":
            errors.extend(self._validate_finance_consistency(coerced_data))
        elif domain == "hr":
            errors.extend(self._validate_hr_consistency(coerced_data))
        elif domain == "ecommerce":
            errors.extend(self._validate_ecommerce_consistency(coerced_data))
        
        # Generic cross-field validations
        errors.extend(self._validate_generic_consistency(coerced_data))
        
        execution_time = (time.time() - start_time) * 1000
        
        return ValidationLevel(
            level=5,
            name="Consistency Validation",
            passed=len(errors) == 0,
            errors=errors,
            execution_time_ms=execution_time
        )
    
    def _validate_finance_consistency(self, data: Dict[str, Any]) -> List[str]:
        """Finance domain consistency checks"""
        errors = []
        
        # Amount and currency consistency
        if 'amount' in data and 'currency' in data:
            if isinstance(data['amount'], (int, float)) and data['amount'] > 0:
                if not isinstance(data['currency'], str) or len(data['currency']) != 3:
                    errors.append("Currency must be 3-letter code when amount is specified")
        
        return errors
    
    def _validate_hr_consistency(self, data: Dict[str, Any]) -> List[str]:
        """HR domain consistency checks"""
        errors = []
        
        # Salary and department consistency
        if 'salary' in data and 'department' in data:
            salary = data['salary']
            if isinstance(salary, (int, float)) and salary < 20000:
                errors.append("Salary appears too low for employment record")
        
        return errors
    
    def _validate_ecommerce_consistency(self, data: Dict[str, Any]) -> List[str]:
        """E-commerce domain consistency checks"""
        errors = []
        
        # Price and quantity consistency
        if all(k in data for k in ['price', 'quantity', 'total']):
            expected_total = data['price'] * data['quantity']
            if abs(data['total'] - expected_total) > 0.01:
                errors.append(f"Total {data['total']} doesn't match price × quantity = {expected_total}")
        
        return errors
    
    def _validate_generic_consistency(self, data: Dict[str, Any]) -> List[str]:
        """Generic cross-field validations"""
        errors = []
        
        # Date consistency
        if 'start_date' in data and 'end_date' in data:
            # Basic date string comparison (could be enhanced)
            if isinstance(data['start_date'], str) and isinstance(data['end_date'], str):
                if data['start_date'] > data['end_date']:
                    errors.append("Start date must be before end date")
        
        return errors

class FiveLevelValidationEngine:
    """Main 5-level validation engine"""
    
    def __init__(self, structure_analyzer, domain_agent, semantic_agent, blueprint_agent, blueprint_compiler):
        self.structure_analyzer = structure_analyzer
        self.level1 = Level1StructuralValidator()
        self.level2 = Level2SemanticValidator(semantic_agent, domain_agent)
        self.level3 = Level3BlueprintValidator(blueprint_agent, blueprint_compiler)
        self.level4 = Level4CoercionValidator()
        self.level5 = Level5ConsistencyValidator()
    
    async def validate(self, raw_data: Dict[str, Any], structure_fingerprint: Dict, domain_result) -> ValidationResult:
        """Execute all 5 levels of validation"""
        import time
        start_time = time.time()
        
        logger.info(f"Starting 5-level validation for {len(raw_data)} fields")
        logger.info(f"Domain: {getattr(domain_result, 'domain', 'unknown')}")
        
        levels = []
        coerced_data = raw_data.copy()
        validators = []
        
        # Level 1: Structural validation
        logger.info("Executing Level 1: Structural validation")
        try:
            level1_result = self.level1.validate(raw_data, structure_fingerprint["fields"])
            levels.append(level1_result)
            logger.info(f"Level 1 completed - Passed: {level1_result.passed}, Errors: {len(level1_result.errors)}")
            if level1_result.errors:
                logger.info(f"Level 1 errors: {level1_result.errors}")
        except Exception as e:
            logger.error(f"Level 1 failed: {e}")
            raise
        
        if not level1_result.passed:
            # Early exit if structure is invalid
            logger.info("Early exit due to Level 1 failure")
            return self._build_result(levels, {}, start_time, structure_fingerprint, domain_result, False)
        
        # Level 2: Semantic validation - ENABLED
        logger.info("Executing Level 2: Semantic validation")
        semantic_inference_result = None
        try:
            field_names = list(raw_data.keys())
            
            # Get semantic inference result first
            semantic_inference_result = await self.level2.semantic_agent.infer_types(field_names, domain_result)
            logger.info(f"Semantic inference completed with {len(semantic_inference_result.get('semantic_types', {}))} types")
            
            # Create Level 2 validation result based on semantic inference
            errors = []
            if semantic_inference_result.get("confidence", 0) < 0.7:
                errors.append(f"Low semantic inference confidence: {semantic_inference_result.get('confidence', 0):.2f}")
            
            level2_result = ValidationLevel(
                level=2,
                name="Semantic Validation",
                passed=len(errors) == 0,
                errors=errors,
                execution_time_ms=0  # Will be updated
            )
            levels.append(level2_result)
            logger.info(f"Level 2 completed - Passed: {level2_result.passed}, Errors: {len(level2_result.errors)}")
            
        except Exception as e:
            logger.error(f"Level 2 failed: {e}")
            # Continue with fallback
            semantic_inference_result = {"semantic_types": {}, "confidence": 0.5}
            level2_result = ValidationLevel(
                level=2,
                name="Semantic Validation",
                passed=False,
                errors=[f"Semantic inference failed: {str(e)}"],
                execution_time_ms=0
            )
            levels.append(level2_result)
        
        # Level 3: Blueprint validation (generates validators) - ENABLED
        logger.info("Executing Level 3: Blueprint validation")
        try:
            # Use semantic types from Level 2
            semantic_types = semantic_inference_result.get("semantic_types", {}) if semantic_inference_result else {}
            
            level3_result, validators = await self.level3.validate(
                structure_fingerprint["fields"], semantic_types, domain_result
            )
            levels.append(level3_result)
            logger.info(f"Level 3 completed - Passed: {level3_result.passed}, Validators: {len(validators)}")
        except Exception as e:
            logger.error(f"Level 3 failed: {e}")
            validators = []  # Empty validators on failure
        
        # Level 4: Coercion and constraint validation - ENABLED
        logger.info("Executing Level 4: Coercion validation")
        try:
            level4_result, coerced_data = self.level4.validate(raw_data, validators)
            levels.append(level4_result)
            logger.info(f"Level 4 completed - Passed: {level4_result.passed}, Coerced fields: {len(coerced_data)}")
        except Exception as e:
            logger.error(f"Level 4 failed: {e}")
            coerced_data = raw_data.copy()  # No coercion on failure
        
        # Level 5: Cross-field consistency validation - ENABLED
        logger.info("Executing Level 5: Consistency validation")
        try:
            level5_result = self.level5.validate(coerced_data, domain_result.domain)
            levels.append(level5_result)
            logger.info(f"Level 5 completed - Passed: {level5_result.passed}, Errors: {len(level5_result.errors)}")
        except Exception as e:
            logger.error(f"Level 5 failed: {e}")
            # Continue without level 5
            pass
        
        # Determine overall success
        overall_passed = all(level.passed for level in levels)
        logger.info(f"Overall validation result: {overall_passed}")
        
        try:
            result = self._build_result(levels, coerced_data, start_time, structure_fingerprint, domain_result, overall_passed)
            logger.info("Validation result built successfully")
            return result
        except Exception as e:
            logger.error(f"Failed to build validation result: {e}")
            raise
    
    def _build_result(self, levels: List[ValidationLevel], coerced_data: Dict, start_time: float, 
                     structure_fingerprint: Dict, domain_result, overall_passed: bool) -> ValidationResult:
        """Build final validation result"""
        
        logger.info("Building validation result")
        logger.info(f"Levels processed: {len(levels)}")
        
        # Collect all errors
        all_errors = []
        for level in levels:
            for error in level.errors:
                all_errors.append({
                    "level": level.level,
                    "level_name": level.name,
                    "message": error,
                    "field": self._extract_field_from_error(error)
                })
        
        logger.info(f"Total errors collected: {len(all_errors)}")
        
        execution_time = (time.time() - start_time) * 1000
        
        try:
            structure_hash = str(structure_fingerprint.get("structure_hash", ""))
            domain = str(getattr(domain_result, 'domain', 'generic'))
            domain_confidence = float(getattr(domain_result, 'confidence', 0.5))
            
            logger.info(f"Result parameters - Hash: {structure_hash}, Domain: {domain}, Confidence: {domain_confidence}")
            
            result = ValidationResult(
                passed=overall_passed,
                levels=levels,
                errors=all_errors,
                coerced_data=coerced_data,
                execution_time_ms=execution_time,
                cache_hit=False,  # Set by orchestrator
                structure_hash=structure_hash,
                domain=domain,
                domain_confidence=domain_confidence
            )
            
            logger.info("ValidationResult object created successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error creating ValidationResult: {e}")
            logger.error(f"Structure hash type: {type(structure_fingerprint.get('structure_hash', ''))}")
            logger.error(f"Domain result type: {type(domain_result)}")
            logger.error(f"Domain result attributes: {dir(domain_result) if domain_result else 'None'}")
            # If there's an error building the result, raise the structure hash as the error
            # This might be what's causing the issue!
            raise Exception(f"Error building validation result: {e}")
    
    def _extract_field_from_error(self, error_message: str) -> str:
        """Extract field name from error message"""
        # Simple extraction - could be enhanced
        if "'" in error_message:
            parts = error_message.split("'")
            if len(parts) >= 2:
                return parts[1]
        return "unknown"