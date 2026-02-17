# Project Structure

## Core Architecture
```
governance-compliance-agent/
├── src/                          # Source code
│   ├── agents/                   # LLM agents (secure)
│   │   ├── domain_agent.py       # Domain detection
│   │   ├── semantic_agent.py     # Semantic inference
│   │   ├── blueprint_agent.py    # Blueprint generation
│   │   └── structure_analyzer.py # Metadata extraction
│   ├── core/                     # Core orchestration
│   │   ├── orchestrator.py       # Main coordinator
│   │   └── secure_blueprint_compiler.py # Trust boundary
│   ├── engines/                  # Validation engines
│   │   └── deterministic_executor.py # Deterministic validation
│   ├── api.py                    # HTTP API
│   └── llm_service.py           # LLM abstraction
├── config/                       # Configuration
│   ├── domain_patterns.json     # Domain detection patterns
│   ├── settings.json            # System settings
│   └── validation_vocabulary.json # Validation vocabulary
├── tests/                        # Test suite
│   ├── test_blueprint_compiler.py
│   ├── test_deterministic_execution.py
│   ├── test_enhanced_architecture.py
│   └── test_final_architecture.py
├── docs/                         # Documentation
│   ├── ENHANCED_FINAL_ARCHITECTURE.md # Main architecture
│   ├── COMPONENT_INTEGRATION.md  # Integration guide
│   ├── MIGRATION_PLAN.md        # Migration guide
│   └── [other specs]
├── examples/                     # Example blueprints
├── ui/                          # Web interface
└── README.md                    # Project overview
```

## Security Boundaries
- **LLM Agents**: Never see raw data, only metadata
- **Trust Boundary**: Blueprint compiler validates all LLM output
- **Deterministic Engine**: Only trusted code accesses raw data

## Key Components
1. **ValidationOrchestrator** - Main coordinator
2. **DomainDetectionAgent** - Lightweight domain inference
3. **SemanticInferenceAgent** - Domain-guided type inference
4. **BlueprintGeneratorAgent** - Validation intent generation
5. **SecureBlueprintCompiler** - Trust boundary enforcement
6. **DeterministicExecutor** - Validation execution

## Data Flow
```
Raw Data → Structure Analysis → Domain Detection → Semantic Inference → 
Blueprint Generation → Trust Boundary → Deterministic Validation → Results
```
