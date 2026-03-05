from typing import TypedDict, Annotated, Dict, Any, List, Optional

class AgentState(TypedDict):
    """The state of our conversation graph."""
    messages: Annotated[List[Dict[str, str]], "The list of messages in the conversation"]
    domain: Optional[str]
    intent: Optional[str]
    entities: Optional[Dict[str, Any]]
    confidence: Optional[float]
    final_response: Optional[str]