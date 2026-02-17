"""
LLM Service - Multi-provider abstraction
"""
from typing import Dict, Any
import httpx
import json
import logging

logger = logging.getLogger(__name__)

class LLMService:
    """Multi-provider LLM abstraction"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.provider = config.get("provider", "ollama")
        self.model = config.get("model", "llama3.2:3b")
        self.url = config.get("url", "http://localhost:11434")
        self.timeout = config.get("timeout", 120)  # Increased to 2 minutes
        
        logger.info(f"LLM Service initialized: {self.provider} - {self.model} at {self.url} (timeout: {self.timeout}s)")
    
    async def call(self, prompt: str) -> str:
        """Call LLM with prompt"""
        if self.provider == "ollama":
            return await self._call_ollama(prompt)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API"""
        try:
            logger.info(f"Calling Ollama API at {self.url} with model {self.model} (timeout: {self.timeout}s)")
            
            async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout, connect=10.0)) as client:
                response = await client.post(
                    f"{self.url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json",
                        "options": {
                            "temperature": 0.1,
                            "top_p": 0.9,
                            "num_predict": 1000
                        }
                    }
                )
                
                if response.status_code != 200:
                    logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                    raise Exception(f"Ollama API error: {response.status_code}")
                
                result = response.json()
                llm_response = result.get("response", "")
                
                if not llm_response.strip():
                    logger.error("Empty response from Ollama")
                    raise Exception("Empty response from LLM")
                
                logger.info(f"Ollama response received: {llm_response[:200]}...")
                return llm_response
                
        except httpx.ReadTimeout as e:
            logger.error(f"LLM call timed out after {self.timeout}s: {e}")
            raise Exception(f"LLM timeout after {self.timeout}s")
        except httpx.ConnectError as e:
            logger.error(f"Failed to connect to Ollama at {self.url}: {e}")
            raise Exception(f"Cannot connect to Ollama at {self.url}")
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            raise