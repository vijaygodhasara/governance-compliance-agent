"""
Final Validation Orchestrator - Coordinates secure validation flow
"""
from typing import Dict, Any, List, Optional
import hashlib
import json
import logging
from dataclasses import dataclass

from ..agents.structure_analyzer import StructureAnalyzer
from ..agents.domain_agent import DomainDetectionAgent
from ..agents.semantic_agent import SemanticInferenceAgent
from ..agents.blueprint_agent import BlueprintGeneratorAgent
from ..engines.blueprint_compiler import BlueprintCompiler
from ..engines.five_level_validator import FiveLevelValidationEngine
from ..llm_service import LLMService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ValidationResult:
    passed: bool
    errors: List[Dict[str, Any]]
    coerced_data: Dict[str, Any]
    execution_time_ms: float
    cache_hit: bool
    structure_hash: str
    domain: str
    domain_confidence: float

class ValidationOrchestrator:
    """
    Main coordinator for secure validation flow.
    Ensures LLM never sees raw data while providing deterministic validation.
    """
    
    def __init__(self, llm_service: LLMService, config: Dict[str, Any]):
        self.llm_service = llm_service
        self.config = config
        
        # Initialize components
        self.structure_analyzer = StructureAnalyzer()
        self.domain_agent = DomainDetectionAgent(llm_service, config)
        self.semantic_agent = SemanticInferenceAgent(llm_service, config)
        self.blueprint_agent = BlueprintGeneratorAgent(llm_service, config)
        self.blueprint_compiler = BlueprintCompiler(config)
        self.validator_engine = FiveLevelValidationEngine(
            self.structure_analyzer, self.domain_agent, self.semantic_agent,
            self.blueprint_agent, self.blueprint_compiler
        )
        
        # Cache for compiled validators
        self.validator_cache: Dict[str, List] = {}
    
    async def validate(self, raw_data: Dict[str, Any]) -> ValidationResult:
        """
        Main validation entry point.
        
        Flow:
        1. Extract structure fingerprint (safe for LLM)
        2. Check cache for existing validators
        3. If cache miss: LLM inference → blueprint → compile
        4. Execute deterministic validation on raw data
        """
        import time
        start_time = time.time()
        
        logger.info(f"Starting validation for data with keys: {list(raw_data.keys())}")
        
        # Step 1: Extract safe structure fingerprint
        logger.info("Step 1: Extracting structure fingerprint")
        structure_fingerprint = self.structure_analyzer.analyze(raw_data)
        structure_hash = structure_fingerprint["structure_hash"]
        logger.info(f"Structure hash: {structure_hash}")
        logger.info(f"Structure fields: {structure_fingerprint.get('fields', {})}")
        
        # Step 2: Domain detection (metadata only)
        logger.info("Step 2: Domain detection")
        try:
            domain_result = await self.domain_agent.detect_domain(structure_fingerprint)
            logger.info(f"Domain detected: {domain_result.domain} (confidence: {domain_result.confidence})")
        except Exception as e:
            logger.error(f"Domain detection failed: {e}")
            # Fallback domain result if detection fails
            from ..agents.domain_agent import DomainResult
            domain_result = DomainResult(
                domain="generic",
                confidence=0.5,
                indicators=[],
                fallback_used=True
            )
            logger.info(f"Using fallback domain: {domain_result.domain}")
        
        # Step 3: Check validator cache - DISABLED for debugging
        cache_key = f"{structure_hash}_{domain_result.domain}"
        cache_hit = False  # Always false for now
        logger.info(f"Cache key: {cache_key} (cache disabled for debugging)")
        
        # Step 4: Execute 5-level validation
        logger.info("Step 4: Starting 5-level validation")
        try:
            validation_result = await self.validator_engine.validate(
                raw_data, structure_fingerprint, domain_result
            )
            logger.info(f"Validation completed - Passed: {validation_result.passed}")
            logger.info(f"Errors found: {len(validation_result.errors)}")
            logger.info(f"Levels executed: {len(validation_result.levels)}")
        except Exception as e:
            logger.error(f"5-level validation failed: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise
        
        # Update cache hit status
        validation_result.cache_hit = cache_hit
        
        total_time = (time.time() - start_time) * 1000
        logger.info(f"Total validation time: {total_time:.2f}ms")
        
        return validation_result
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get validation cache statistics."""
        return {
            "cached_structures": len(self.validator_cache),
            "cache_keys": list(self.validator_cache.keys())
        }
    
    def clear_cache(self) -> None:
        """Clear validator cache."""
        self.validator_cache.clear()