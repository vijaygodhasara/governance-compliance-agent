"""
Blueprint Generator Agent - Domain-aware validation intent
"""
from typing import Dict, Any

class BlueprintGeneratorAgent:
    """LLM-based validation blueprint generation"""
    
    def __init__(self, llm_service, config):
        self.llm_service = llm_service
        self.config = config
    
    async def generate_blueprint(self, fields: Dict, semantic_types: Dict, domain_result=None) -> Dict[str, Any]:
        """Generate validation blueprint using LLM from fingerprint + domain"""
        
        import logging
        logger = logging.getLogger(__name__)
        
        domain = getattr(domain_result, 'domain', 'generic')
        domain_confidence = getattr(domain_result, 'confidence', 0.5)
        
        logger.info(f"Blueprint generation starting for {len(fields)} fields in {domain} domain")
        logger.info(f"Semantic types available: {list(semantic_types.keys())}")
        
        prompt = f"""
        Generate validation blueprint for these EXACT fields in the {domain} domain:
        
        ACTUAL Structure fields: {fields}
        Semantic types detected: {semantic_types}
        Domain: {domain} (confidence: {domain_confidence})
        
        IMPORTANT: Generate constraints for EVERY field listed in the structure fields above.
        Do not add constraints for fields that don't exist in the actual data.
        
        Create validation constraints for each field based on:
        1. Semantic type (email, currency, phone, etc.)
        2. Domain context (finance, hr, ecommerce, etc.)
        3. Business logic requirements
        
        Available constraint types:
        - type: email, phone, currency, integer, decimal, date, text, boolean, identifier
        - required: true/false
        - min/max: numeric bounds
        - positive: true for amounts/quantities
        - format: regex patterns
        - length: min/max string length
        
        Domain-specific rules:
        - ecommerce: prices positive, quantities integer, product_id required
        - finance: amounts positive, currencies need precision
        - hr: salaries positive, dates reasonable ranges
        
        Return JSON blueprint with constraints for ALL fields in the structure:
        {{
            "product_id": {{"type": "identifier", "required": true}},
            "sku": {{"type": "identifier", "required": true}},
            "price": {{"type": "currency", "positive": true, "precision": 2}},
            "quantity": {{"type": "integer", "min": 1}},
            "order_id": {{"type": "identifier", "required": true}},
            "customer_id": {{"type": "identifier", "required": false}}
        }}
        """
        
        try:
            logger.info(f"Calling LLM for blueprint generation")
            response = await self.llm_service.call(prompt)
            logger.info(f"LLM blueprint response received: {response[:200]}...")
            
            import json
            blueprint = json.loads(response)
            
            # Validate blueprint structure
            if not isinstance(blueprint, dict):
                raise ValueError("Blueprint must be a dictionary")
            
            logger.info(f"Blueprint generation completed: {len(blueprint)} field constraints")
            return blueprint
            
        except Exception as e:
            logger.error(f"LLM blueprint generation failed: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            # Fallback to heuristic blueprint generation
            logger.info("Falling back to heuristic blueprint generation")
            return self._heuristic_blueprint(fields, semantic_types, domain)
    
    def _heuristic_blueprint(self, fields: Dict, semantic_types: Dict, domain: str) -> Dict[str, Any]:
        """Fallback heuristic blueprint generation"""
        blueprint = {}
        
        for field_name, field_type in fields.items():
            # Get semantic type if available
            semantic_info = semantic_types.get(field_name, {})
            semantic_type = semantic_info.get("type", "text")
            
            # Generate constraints based on semantic type
            if semantic_type == "email_address":
                blueprint[field_name] = {"type": "email", "required": True}
            elif semantic_type == "integer":
                blueprint[field_name] = {"type": "integer", "min": 0}
            elif semantic_type == "currency":
                blueprint[field_name] = {"type": "currency", "positive": True, "precision": 2}
            elif semantic_type == "phone_number":
                blueprint[field_name] = {"type": "phone", "required": True}
            elif semantic_type == "date":
                blueprint[field_name] = {"type": "date", "required": False}
            elif semantic_type == "identifier":
                blueprint[field_name] = {"type": "text", "required": True, "min_length": 1}
            else:
                blueprint[field_name] = {"type": "text", "required": False}
        
        return blueprint