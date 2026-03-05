from typing import List
from pydantic import BaseModel, Field
from .entity import EntityValue

class IntentValue(BaseModel):
    """Structured output for intent classification."""
    domain: str = Field(description="The identified domain (e.g., banking, travel)")
    intent: str = Field(description="The identified intent")
    confidence: float = Field(description="Confidence score from 0.0 to 1.0. Lower than 0.7 should trigger human review.")
    entities: List[EntityValue] = Field(default_factory=list, description="List of parameters extracted (optional in first stage)")
    
