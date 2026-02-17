"""
Structure Analyzer - Extracts safe metadata fingerprints
"""
from typing import Dict, Any
import hashlib
import json

class StructureAnalyzer:
    """Extracts structural fingerprints without exposing raw data"""
    
    def analyze(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract safe metadata fingerprint"""
        
        # Extract field names and observed types
        fields = {}
        for field_name, value in raw_data.items():
            if isinstance(value, str):
                fields[field_name] = "string"
            elif isinstance(value, int):
                fields[field_name] = "integer"
            elif isinstance(value, float):
                fields[field_name] = "number"
            elif isinstance(value, bool):
                fields[field_name] = "boolean"
            elif isinstance(value, list):
                fields[field_name] = "array"
            elif isinstance(value, dict):
                fields[field_name] = "object"
            else:
                fields[field_name] = "unknown"
        
        # Create structure hash
        structure_str = json.dumps(fields, sort_keys=True)
        structure_hash = hashlib.md5(structure_str.encode()).hexdigest()
        
        return {
            "fields": fields,
            "structure_hash": structure_hash,
            "field_count": len(fields)
        }