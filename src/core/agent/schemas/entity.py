from pydantic import BaseModel, Field

class EntityValue(BaseModel):
    """Extracted entity from user query."""
    name: str = Field(description="Name of the parameter/entity")
    value: str = Field(description="Extracted value of the parameter")
    confidence: float = Field(description="Confidence score from 0.0 to 1.0. Lower than 0.7 should trigger human review.")

