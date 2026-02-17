"""Simple server to run the validation system"""
import uvicorn
from src.api import app

if __name__ == "__main__":
    print("Starting Secure Validation System...")
    print("UI available at: http://localhost:8000")
    print("API docs at: http://localhost:8000/docs")
    print("LLM never sees your data - only metadata!")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )