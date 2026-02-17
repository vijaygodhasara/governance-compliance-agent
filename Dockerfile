FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt requirements-py313.txt ./

# Try multiple installation methods
RUN pip install --upgrade pip && \
    (pip install -r requirements.txt || \
     pip install -r requirements-py313.txt || \
     pip install --only-binary=all fastapi uvicorn httpx pydantic python-multipart)

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY ui/ ./ui/
COPY server.py .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start server
CMD ["python", "server.py"]