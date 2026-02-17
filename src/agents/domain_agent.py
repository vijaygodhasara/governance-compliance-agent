from typing import Dict, List, Any
import json
import re
from dataclasses import dataclass

@dataclass
class DomainResult:
    domain: str
    confidence: float
    indicators: List[str]
    fallback_used: bool


class DomainDetectionAgent:
    """
    LLM-driven domain detection using metadata only.
    No predefined domains. No raw data exposure.
    """

    def __init__(self, llm_service, config):
        self.llm_service = llm_service
        self.config = config
        self.min_confidence = config.get("domain", {}).get("min_confidence", 0.6)

    # ---------------- PUBLIC API ----------------

    async def detect_domain(self, structure_fingerprint: Dict[str, Any]) -> DomainResult:
        self._validate_metadata_only(structure_fingerprint)

        fields = list(structure_fingerprint.get("fields", {}).keys())
        types = structure_fingerprint.get("fields", {})

        try:
            result = await self._llm_domain_detection(fields, types)

            # Confidence gate (LLM uncertainty)
            if result.confidence < self.min_confidence:
                return DomainResult(
                    domain="unknown",
                    confidence=result.confidence,
                    indicators=result.indicators,
                    fallback_used=True
                )

            return result

        except Exception:
            # Structural failure only
            return DomainResult(
                domain="unknown",
                confidence=0.0,
                indicators=[],
                fallback_used=True
            )

    # ---------------- LLM LOGIC ----------------

    async def _llm_domain_detection(
        self,
        field_names: List[str],
        observed_types: Dict[str, str]
    ) -> DomainResult:

        prompt = f"""
You are a domain inference engine.

Task:
Infer the most likely data domain using ONLY field names and field types.
Do NOT assume predefined domains.

Input:
- Field names: {field_names}
- Field types (metadata only): {observed_types}

Rules:
1. Infer a concise domain label (snake_case, lowercase).
   Examples:
   - ecommerce_product
   - financial_transaction
   - hr_employee
   - healthcare_patient
2. If multiple domains apply, choose the dominant one.
3. Indicators must be semantic concepts inferred from fields
   (NOT raw field names unless meaningful).
4. Confidence scoring:
   - 0.90–1.00 → very strong domain signal
   - 0.75–0.89 → strong
   - 0.60–0.74 → moderate
   - <0.60 → weak / ambiguous
5. If domain is unclear, still make your best guess but lower confidence.
6. Output VALID JSON ONLY. No explanations.

Response format:
{{
  "domain": "<domain_name>",
  "confidence": <float between 0 and 1>,
  "indicators": ["pricing", "inventory", "product_identity"]
}}
"""

        response = await self.llm_service.call(prompt)
        parsed = json.loads(response)

        domain = self._sanitize_domain(parsed.get("domain", "unknown"))
        confidence = float(parsed.get("confidence", 0.0))
        indicators = parsed.get("indicators", [])

        return DomainResult(
            domain=domain,
            confidence=min(max(confidence, 0.0), 1.0),
            indicators=indicators[:5],
            fallback_used=False
        )

    # ---------------- SECURITY ----------------

    def _validate_metadata_only(self, structure_fingerprint: Dict[str, Any]):
        forbidden = {"values", "data", "raw_data", "content", "samples"}
        for key in structure_fingerprint:
            if key in forbidden:
                raise SecurityError(f"Forbidden key detected: {key}")

        for field, meta in structure_fingerprint.get("fields", {}).items():
            if isinstance(meta, dict) and "value" in meta:
                raise SecurityError(f"Raw value detected in field: {field}")

    # ---------------- UTILITIES ----------------

    def _sanitize_domain(self, domain: str) -> str:
        domain = domain.lower().strip()
        domain = re.sub(r"[^a-z0-9_]", "", domain)
        return domain or "unknown"


class SecurityError(Exception):
    pass
