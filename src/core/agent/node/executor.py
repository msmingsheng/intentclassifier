from src.core.agent.state.agentstate import AgentState
from registry import registry
from langchain_openai import ChatOpenAI
import json

def executor_node(llm: ChatOpenAI):
    """Factory that returns the executor node function."""
    
    async def _node(state: AgentState):
        """Extracts entities based on detected domain and routes to API."""
        print("--- Executor Node ---")
        
        intent_name = state["intent"]
        last_user_message = state["messages"][-1]["content"]
        
        intent_info = registry.get_intent(intent_name)
        if not intent_info:
            return {"final_response": f"Error: Unknown intent '{intent_name}'."}
        
        # STAGE 2: ENTITY EXTRACTION
        # Check if the intent has entities to extract
        entities = state.get("entities", {})
        
        if intent_info.entities and not entities:
            print(f"--- Extracting entities for {intent_name} ---")
            extraction_prompt = registry.get_extraction_prompt(intent_name)
            
            # Simple JSON extraction without a formal schema for flexibility
            # Or we could use with_structured_output if we had a dynamic schema
            response = await llm.ainvoke([
                {"role": "system", "content": extraction_prompt},
                {"role": "user", "content": last_user_message}
            ])
            
            try:
                # LLM might return a JSON block or just a string
                content = response.content
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                entities = json.loads(content)
            except Exception as e:
                print(f"Failed to parse entities: {e}")
                entities = {}

        endpoint = intent_info.endpoint
        
        # Simulation: Call the endpoint
        response = (
            f"Successfully routed to {endpoint} (Domain: {intent_info.domain}).\n"
            f"Intent: {intent_name}\n"
            f"Payload (Entities): {entities}"
        )
        return {
            "entities": entities,
            "final_response": response
        }

    return _node
