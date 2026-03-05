### Common Intent Classifying Router

#### Logic Flow Validation

Proposed two-stage approach is much more robust for complex agents:
1. Stage 1 (Classifier): Identify the Domain and Intent with high-level descriptions. This keeps the prompt concise and reduces "hallucination" of entities before the context is established.
2. Stage 2 (Executor/Refiner): Once the intent is known, use the specific YAML schema for that intent to extract exactly what's needed. This allows for specialized prompts per intent.

maybe : we can have a execution node, to use the configured endpoint to call agent/services 