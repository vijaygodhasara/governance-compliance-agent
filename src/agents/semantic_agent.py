"""
Semantic Inference Agent - Domain-guided type inference
"""
from typing import List, Dict, Any

class SemanticInferenceAgent:
    """LLM-based semantic type inference from field names only"""
    
    def __init__(self, llm_service, config):
        self.llm_service = llm_service
        self.config = config
    
    async def infer_types(self, field_names: List[str], domain_result=None) -> Dict[str, Any]:
        """Infer semantic types from field names using LLM"""
        
        import logging
        logger = logging.getLogger(__name__)
        
        domain = getattr(domain_result, 'domain', 'generic')
        logger.info(f"Semantic inference starting for {len(field_names)} fields in {domain} domain")
        
        prompt = f"""
        Infer semantic types for these field names in the {domain} domain:
        
        Field names: {field_names}
        Domain context: {domain}
        
        Available semantic types:
        - email_address: Email addresses
        - phone_number: Phone numbers
        - currency: Monetary amounts
        - integer: Whole numbers (age, count, etc.)
        - decimal: Decimal numbers
        - date: Date values
        - text: General text
        - boolean: True/false values
        - identifier: IDs, codes, references
        
        Domain-specific guidance:
        - finance: amount=currency, account_number=identifier, transaction_id=identifier
        - hr: salary=currency, employee_id=identifier, hire_date=date
        - ecommerce: price=currency, quantity=integer, product_id=identifier
        
        Return JSON with semantic types and confidence scores:
        {{
            "semantic_types": {{
                "field_name": {{"type": "semantic_type", "confidence": 0.9}}
            }},
            "confidence": 0.8,
            "field_count": {len(field_names)}
        }}
        """
        
        try:
            logger.info(f"Calling LLM for semantic inference")
            response = await self.llm_service.call(prompt)
            logger.info(f"LLM semantic response received: {response[:200]}...")
            
            import json
            result = json.loads(response)
            
            # Validate response structure
            if "semantic_types" not in result:
                raise ValueError("Invalid LLM response format")
            
            logger.info(f"Semantic inference completed: {len(result.get('semantic_types', {}))} types inferred")
            return result
            
        except Exception as e:
            logger.error(f"LLM semantic inference failed: {e}")
            # Fallback to heuristic inference
            logger.info("Falling back to heuristic semantic inference")
            return self._heuristic_inference(field_names, domain)
    
    def _heuristic_inference(self, field_names: List[str], domain: str) -> Dict[str, Any]:
        """Fallback heuristic inference"""
        semantic_types = {}
        
        for field in field_names:
            field_lower = field.lower()
            
            if 'email' in field_lower:
                semantic_types[field] = {"type": "email_address", "confidence": 0.9}
            elif 'age' in field_lower:
                semantic_types[field] = {"type": "integer", "confidence": 0.8}
            elif 'amount' in field_lower or 'price' in field_lower or 'salary' in field_lower:
                semantic_types[field] = {"type": "currency", "confidence": 0.8}
            elif 'phone' in field_lower:
                semantic_types[field] = {"type": "phone_number", "confidence": 0.8}
            elif 'date' in field_lower:
                semantic_types[field] = {"type": "date", "confidence": 0.8}
            elif 'id' in field_lower or 'number' in field_lower:
                semantic_types[field] = {"type": "identifier", "confidence": 0.7}
            else:
                semantic_types[field] = {"type": "text", "confidence": 0.6}
        
        return {
            "semantic_types": semantic_types,
            "confidence": 0.7,
            "field_count": len(field_names)
        }