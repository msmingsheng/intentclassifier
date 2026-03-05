import yaml
import os
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class IntentDefinition(BaseModel):
    name: str
    domain: str
    description: str
    entities: Dict[str, str]  # name -> description
    endpoint: Optional[str] = None

class AgentRegistry:
    def __init__(self, directory: str = None):
        if directory is None:
            # Default to the directory where this file is located
            directory = os.path.dirname(__file__)
        self.intents: Dict[str, IntentDefinition] = {}
        self.load_from_directory(directory)

    def load_from_directory(self, directory: str):
        if not os.path.isdir(directory):
            print(f"Warning: {directory} not found or is not a directory.")
            return

        for filename in sorted(os.listdir(directory)):
            if filename.endswith(".yaml") or filename.endswith(".yml"):
                domain = os.path.splitext(filename)[0]
                filepath = os.path.join(directory, filename)
                self.load_from_yaml(filepath, domain)

    def load_from_yaml(self, yaml_path: str, domain: str):
        with open(yaml_path, 'r') as f:
            try:
                config = yaml.safe_load(f)
            except yaml.YAMLError as exc:
                print(f"Error loading {yaml_path}: {exc}")
                return

            if not config or 'intents' not in config:
                return
            
            for name, info in config['intents'].items():
                self.intents[name] = IntentDefinition(
                    name=name,
                    domain=domain,
                    description=info.get('description', ''),
                    entities=info.get('entities', {}),
                    endpoint=info.get('endpoint')
                )

    def get_classification_prompt(self) -> str:
        prompt = (
            "You are an intent classifier. Your goal is to identify the user's intent "
            "and the corresponding domain. Respond with JSON containing 'intent', "
            "'confidence', and 'domain'.\n\n"
            "Available Intents:\n"
        )
        for name, info in self.intents.items():
            prompt += f"- {name} (Domain: {info.domain}): {info.description}\n"
        
        prompt += "\nIf the user's intent is unclear or not in the list, provide a low confidence score (e.g., < 0.7)."
        return prompt

    def get_extraction_prompt(self, intent_name: str) -> str:
        intent_info = self.get_intent(intent_name)
        if not intent_info:
            return ""
        
        prompt = (
            f"You are an entity extractor for the intent '{intent_name}' in the '{intent_info.domain}' domain. "
            "Extract the following entities from the user query:\n"
        )
        for entity_name, description in intent_info.entities.items():
            prompt += f"- {entity_name}: {description}\n"
        
        prompt += "\nRespond with a JSON object where keys are entity names and values are the extracted data."
        return prompt

    def get_intent(self, name: str) -> Optional[IntentDefinition]:
        return self.intents.get(name)

# Global registry instance
# It will automatically load all YAML files in the registry/ folder
registry = AgentRegistry()
