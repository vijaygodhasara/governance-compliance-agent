# User Flow Guide

## Getting Started

### 1. Quick Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Start Ollama (for local LLM)
ollama serve
ollama pull llama3.2:3b

# Run validation server
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload

# Access web interface
open http://localhost:8000
```

### 2. Web Interface Usage

#### Single Document Validation
1. **Open Web UI**: Navigate to http://localhost:8000
2. **Load Sample Data**: Click "Load Sample" to cycle through domain examples
3. **Paste Your Data**: Enter JSON data in the textarea
4. **Validate**: Click "Validate Document" to run 5-level validation
5. **Review Results**: See detailed validation results for each level

#### Sample Data Examples
```json
// E-commerce data
{
  "product_id": "PROD123",
  "sku": "ABC-DEF-001", 
  "price": "29.99",
  "quantity": "5",
  "order_id": "ORD789"
}

// Finance data
{
  "transaction_id": "TXN-001",
  "amount": "1250.75",
  "currency": "USD",
  "account_number": "123456789"
}

// HR data
{
  "employee_id": "EMP001",
  "salary": "75000",
  "department": "Engineering",
  "hire_date": "2023-06-15"
}
```

### 3. API Usage

#### Single Validation
```bash
curl -X POST http://localhost:8000/validate \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "email": "user@example.com",
      "age": "25",
      "phone": "+1234567890"
    }
  }'
```

#### Batch Processing
```bash
curl -X POST http://localhost:8000/batch \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {"email": "user1@test.com", "age": "30"},
      {"email": "user2@test.com", "age": "25"}
    ]
  }'
```

## Understanding Validation Results

### Response Structure
```json
{
  "passed": true,
  "domain": "ecommerce",
  "domain_confidence": 0.95,
  "execution_time_ms": 245.7,
  "levels": [
    {
      "level": 1,
      "name": "Structural Validation",
      "passed": true,
      "errors": [],
      "execution_time_ms": 2.1
    },
    {
      "level": 2, 
      "name": "Semantic Validation",
      "passed": true,
      "errors": [],
      "execution_time_ms": 156.3
    }
  ],
  "coerced_data": {
    "price": 29.99,
    "quantity": 5
  },
  "errors": []
}
```

### Validation Levels Explained

#### Level 1: Structural Validation
- **What it does**: Checks basic data structure and types
- **Test cases**: Field presence, type matching, JSON integrity
- **Example**: Ensures required fields exist and have correct types

#### Level 2: Semantic Validation  
- **What it does**: Infers semantic meaning from field names
- **Test cases**: Email detection, currency identification, phone recognition
- **Example**: Recognizes "email" field should be email address type

#### Level 3: Blueprint Validation
- **What it does**: Generates validation constraints using AI
- **Test cases**: Domain-aware rule creation, constraint completeness
- **Example**: Creates "positive amount" rule for ecommerce prices

#### Level 4: Coercion & Validation
- **What it does**: Converts types and applies constraints
- **Test cases**: String-to-number conversion, format validation
- **Example**: Converts "29.99" string to 29.99 number

#### Level 5: Consistency Validation
- **What it does**: Checks relationships between fields
- **Test cases**: Cross-field validation, business logic
- **Example**: Ensures price × quantity = total in ecommerce

## Domain Detection

### How It Works
The system automatically detects your data's business domain:

1. **Analyzes field names** (product_id, transaction_id, employee_id)
2. **Identifies patterns** (price + quantity = ecommerce)
3. **Applies domain-specific rules** (positive amounts in finance)
4. **Provides confidence score** (0.0 to 1.0)

### Supported Domains
- **Finance**: Transactions, payments, accounts
- **E-commerce**: Products, orders, customers  
- **HR**: Employees, payroll, benefits
- **Healthcare**: Patients, treatments, records
- **Education**: Students, courses, grades
- **CRM**: Customers, leads, sales
- **Generic**: Mixed or unknown data

## Common Use Cases

### 1. API Input Validation
```python
# Validate incoming API data
@app.post("/users")
async def create_user(user_data: dict):
    validation = await orchestrator.validate(user_data)
    if not validation.passed:
        raise HTTPException(400, validation.errors)
    return create_user_record(validation.coerced_data)
```

### 2. Data Quality Assurance
```python
# Validate data pipeline inputs
def validate_data_batch(records):
    results = []
    for record in records:
        result = await orchestrator.validate(record)
        results.append({
            "record": record,
            "valid": result.passed,
            "domain": result.domain,
            "errors": result.errors
        })
    return results
```

### 3. ETL Pipeline Validation
```python
# Validate transformed data
def validate_etl_output(transformed_data):
    validation = await orchestrator.validate(transformed_data)
    
    # Log validation results
    logger.info(f"Domain: {validation.domain}")
    logger.info(f"Passed: {validation.passed}")
    
    # Apply coerced data
    return validation.coerced_data if validation.passed else None
```

## Configuration

### LLM Settings
Edit `config/settings.json`:
```json
{
  "llm": {
    "provider": "ollama",
    "model": "llama3.2:3b", 
    "url": "http://localhost:11434",
    "timeout": 120
  }
}
```

### Validation Thresholds
```json
{
  "validation": {
    "confidence_threshold": 0.7
  },
  "domain": {
    "confidence_threshold": 0.7
  }
}
```

## Troubleshooting

### Common Issues

#### LLM Connection Errors
- **Problem**: "Connection failed" errors
- **Solution**: Ensure Ollama is running on correct port
- **Check**: `curl http://localhost:11434/api/tags`

#### Low Domain Confidence
- **Problem**: Domain detected as "generic" with low confidence
- **Solution**: Use more descriptive field names
- **Example**: Change "id" to "product_id" or "transaction_id"

#### Validation Timeouts
- **Problem**: Requests timing out
- **Solution**: Increase timeout in config or use smaller data batches
- **Config**: Set `"timeout": 180` for slower LLMs

#### Type Coercion Issues
- **Problem**: Data not converting as expected
- **Solution**: Check field naming and semantic type detection
- **Debug**: Review Level 2 semantic validation results

### Performance Optimization

#### Enable Caching
- First validation: ~360ms (with LLM calls)
- Cached validation: ~10ms (structure + domain cache hit)
- Cache key: structure hash + detected domain

#### Batch Processing
- Use `/batch` endpoint for multiple documents
- Process up to 100 documents per request
- Automatic domain distribution analysis

#### Local LLM Setup
- Use Ollama for fastest response times
- Recommended models: `llama3.2:3b`, `qwen2.5:14b`
- GPU acceleration significantly improves performance

This guide covers the essential user flows for the 5-level validation system with domain-aware intelligence.