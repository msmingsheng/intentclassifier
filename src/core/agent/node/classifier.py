from src.core.agent.state.agentstate import AgentState
from registry import registry
from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

def classifier_node(structured_llm: ChatOpenAI):
    """Factory that returns the classifier node function."""
    
    async def _node(state: AgentState):
        """Extracts intent and domain with dynamic prompt and HITL."""
        print("--- Classifier Node ---")
        last_user_message = state["messages"][-1]["content"]
        
        # STAGE 1 PROMPT: FOCUS ON DOMAIN AND INTENT
        system_prompt = registry.get_classification_prompt()
        
        response = await structured_llm.ainvoke([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": last_user_message}
        ])
        
        current_intent = response.intent
        current_domain = response.domain
        current_confidence = response.confidence
        extracted_entities = {e.name: e.value for e in response.entities}

        # Dynamic HITL for low confidence
        if current_confidence < 0.7:
            print(f"--- LOW CONFIDENCE ({current_confidence}) TRIGGERING INTERRUPT ---")
            
            human_input = interrupt({
                "reason": "low_confidence",
                "confidence": current_confidence,
                "extracted": {
                    "domain": current_domain,
                    "intent": current_intent,
                }
            })
            
            # If human provides a dictionary (resumed), use those values
            if isinstance(human_input, dict):
                current_intent = human_input.get("intent", current_intent)
                current_domain = human_input.get("domain", current_domain)
                print("--- Human has provided/confirmed extraction ---")
        
        return {
            "intent": current_intent,
            "domain": current_domain,
            "confidence": current_confidence,
            "entities": extracted_entities # Might be empty, which is fine
        }
    
    return _node
