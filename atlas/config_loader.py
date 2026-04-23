from pydantic import BaseModel, Field
from typing import List
import yaml
import os

class ModelConfig(BaseModel):
    name: str
    temperature: float = 0.3
    top_p: float = 0.9
    num_ctx: int = 4096

class PersonaConfig(BaseModel):
    name: str
    system_prompt: str

class MemoryConfig(BaseModel):
    top_k: int = 5
    min_similarity: float = 0.7

class GuardrailsConfig(BaseModel):
    enabled: bool = True
    blocked_topics: List[str]

class AtlasConfig(BaseModel):
    model: ModelConfig
    persona: PersonaConfig
    memory: MemoryConfig
    guardrails: GuardrailsConfig

def load_config(path="config/atlas.yaml") -> AtlasConfig:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Configuration introuvable : {path}")
    
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    # C'est ici que Pydantic valide les données
    return AtlasConfig(**data)