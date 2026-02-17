"""Main API Server - Secure Validation System"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Any, Optional
import json
import time
import logging
from datetime import datetime
from .core.orchestrator import ValidationOrchestrator
from .llm_service import LLMService

# Load configuration
with open("config/settings.json", "r", encoding="utf-8") as f:
    config = json.load(f)

app = FastAPI(
    title="Secure Validation System",
    version=config["system"]["version"],
    description="Enterprise-grade validation with zero data exposure to LLM"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config["api"]["cors_origins"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve UI at root
app.mount("/static", StaticFiles(directory="ui"), name="static")

# Global orchestrator
orchestrator = None
metrics = {
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
    "start_time": time.time()
}

# Request models
class ValidateRequest(BaseModel):
    data: Any
    domain: Optional[str] = None

class BatchRequest(BaseModel):
    documents: List[Any]

class ConfigRequest(BaseModel):
    provider: str
    url: str
    model: str
    api_key: Optional[str] = None
    temperature: float = 0.1
    max_tokens: int = 4000
    timeout: int = 30
    enabled: bool = True

@app.on_event("startup")
async def startup():
    global orchestrator
    try:
        logging.info("Initializing LLM service")
        llm_service = LLMService(config["llm"])
        logging.info("Initializing ValidationOrchestrator")
        orchestrator = ValidationOrchestrator(llm_service, config)
        logging.info("Orchestrator initialized successfully")
    except Exception as e:
        logging.error(f"Failed to initialize orchestrator: {e}")
        orchestrator = None

@app.on_event("shutdown") 
async def shutdown():
    pass  # No cleanup needed for enhanced orchestrator

@app.get("/", response_class=FileResponse)
async def root():
    return FileResponse("ui/index.html")

@app.post("/validate")
async def validate(request: ValidateRequest):
    metrics["total_requests"] += 1
    
    logging.info(f"Validation request received for data: {request.data}")
    
    if not orchestrator:
        metrics["failed_requests"] += 1
        logging.error("Orchestrator not initialized")
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        logging.info("Calling orchestrator.validate()")
        result = await orchestrator.validate(request.data)
        logging.info(f"Orchestrator returned result: passed={result.passed}")
        
        # Convert ValidationResult to dict for API response
        response = {
            "passed": result.passed,
            "domain": result.domain,
            "domain_confidence": result.domain_confidence,
            "errors": result.errors,
            "coerced_data": result.coerced_data,
            "execution_time_ms": result.execution_time_ms,
            "levels": [{
                "level": level.level,
                "name": level.name,
                "passed": level.passed,
                "errors": level.errors,
                "execution_time_ms": level.execution_time_ms
            } for level in result.levels],
            "cache_hit": result.cache_hit,
            "structure_hash": result.structure_hash
        }
        
        logging.info(f"API response prepared with {len(response['levels'])} levels")
        metrics["successful_requests"] += 1
        return response
        
    except Exception as e:
        metrics["failed_requests"] += 1
        import traceback
        error_details = {
            "error": str(e),
            "type": type(e).__name__,
            "traceback": traceback.format_exc()
        }
        logging.error(f"Validation error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")

@app.post("/batch")
async def batch(request: BatchRequest):
    metrics["total_requests"] += 1
    
    if not orchestrator:
        metrics["failed_requests"] += 1
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        results = []
        domains = {}
        
        for doc in request.documents:
            result = await orchestrator.validate(doc)
            
            # Convert ValidationResult to dict
            result_dict = {
                "passed": result.passed,
                "domain": result.domain,
                "domain_confidence": result.domain_confidence,
                "errors": result.errors,
                "coerced_data": result.coerced_data,
                "execution_time_ms": result.execution_time_ms,
                "levels": [{
                    "level": level.level,
                    "name": level.name,
                    "passed": level.passed,
                    "errors": level.errors,
                    "execution_time_ms": level.execution_time_ms
                } for level in result.levels],
                "cache_hit": result.cache_hit,
                "structure_hash": result.structure_hash
            }
            
            results.append(result_dict)
            
            # Track domain distribution
            domain = result.domain
            domains[domain] = domains.get(domain, 0) + 1
        
        metrics["successful_requests"] += 1
        
        passed_count = sum(1 for r in results if r["passed"])
        total_time = sum(r["execution_time_ms"] for r in results)
        
        return {
            "batch_id": f"batch_{int(time.time())}",
            "processed": len(results),
            "failed": len(results) - passed_count,
            "processing_time_ms": total_time,
            "domains": domains,
            "results": results
        }
    except Exception as e:
        metrics["failed_requests"] += 1
        logging.error(f"Batch error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/config/test")
async def test_config(request: ConfigRequest):
    try:
        import httpx
        if request.provider == "ollama":
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{request.url}/api/tags")
                if response.status_code == 200:
                    return {"status": "success", "model": request.model}
        raise HTTPException(status_code=400, detail="Connection failed")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/config/update")
async def update_config(request: ConfigRequest):
    try:
        config["llm"]["provider"] = request.provider
        config["llm"]["url"] = request.url
        config["llm"]["model"] = request.model
        config["llm"]["api_key"] = request.api_key
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
async def get_metrics():
    uptime = time.time() - metrics["start_time"]
    return {
        "total_requests": metrics["total_requests"],
        "successful_requests": metrics["successful_requests"],
        "failed_requests": metrics["failed_requests"],
        "success_rate": metrics["successful_requests"] / max(1, metrics["total_requests"]),
        "uptime_seconds": uptime,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy", 
        "system": "Secure Validation System",
        "data_exposure": "NONE - LLM sees only metadata",
        "timestamp": datetime.now().isoformat()
    }