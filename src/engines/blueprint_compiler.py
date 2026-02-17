"""
Blueprint Compiler - Trust boundary enforcement
"""
from typing import Dict, Any, List

class BlueprintCompiler:
    """Compiles validation blueprints to deterministic validators"""
    
    def __init__(self, config):
        self.config = config
    
    def compile_blueprint(self, blueprint: Dict[str, Any]) -> List:
        """Compile blueprint to validators"""
        
        validators = []
        
        for field_name, constraints in blueprint.items():
            validator = {
                "field": field_name,
                "type": constraints.get("type", "text"),
                "required": constraints.get("required", False),
                "constraints": constraints
            }
            validators.append(validator)
        
        return validators