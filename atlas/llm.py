import requests
import json
import time
import os
from datetime import datetime, timezone
from functools import wraps
from atlas.memory import AtlasMemory
from atlas.config_loader import load_config

def traced(log_path="traces.jsonl"):
    def decorator(func):
        @wraps(func)
        def wrapper(self, user_text, past_memories, *args, **kwargs):
            start_time = time.perf_counter()
            
            response_text, metrics = func(self, user_text, past_memories, *args, **kwargs)
            
            end_time = time.perf_counter()
            latency_ms = (end_time - start_time) * 1000

            trace = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "model": self.model_name,
                "user_message": user_text[:50] + "...",
                "assistant_message": response_text,
                "prompt_tokens": metrics.get("prompt_eval_count", 0),
                "completion_tokens": metrics.get("eval_count", 0),
                "latency_ms": round(latency_ms, 2),
                "memory_hits": len(past_memories)
            }

            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(trace) + "\n")
            
            return response_text
        return wrapper
    return decorator

class AtlasClient:
    def __init__(self, timeout: int = 60):
        """
        Initialisation via la configuration centralisée (Pydantic).
        """
        self.cfg = load_config()
        
        self.url = "http://localhost:11434/api/chat"
        self.model_name = self.cfg.model.name
        self.temperature = self.cfg.model.temperature
        self.num_ctx = self.cfg.model.num_ctx
        
        self.timeout = timeout
        self.history = []
        self.memory = AtlasMemory()

    @traced(log_path="traces.jsonl")
    def chat(self, user_text, past_memories):
        """
        Cycle de chat utilisant le Persona et les paramètres du YAML.
        """
        context = "\n".join(past_memories)
        
        system_prompt = f"{self.cfg.persona.system_prompt}\n\nSOUVENIRS RÉCUPÉRÉS :\n{context}"
        
        messages = [{"role": "system", "content": system_prompt}] + \
                   self.history + [{"role": "user", "content": user_text}]

        full_response = ""
        final_metrics = {}

        try:
            response = requests.post(self.url, json={
                "model": self.model_name,
                "messages": messages,
                "stream": True,
                "options": {
                    "temperature": self.temperature,
                    "num_ctx": self.num_ctx,
                    "top_p": self.cfg.model.top_p
                }
            }, stream=True, timeout=self.timeout)

            print(f"{self.cfg.persona.name} > ", end="", flush=True)
            
            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line.decode('utf-8'))
                    if "message" in chunk:
                        content = chunk["message"]["content"]
                        print(content, end="", flush=True)
                        full_response += content
                    
                    if chunk.get("done"):
                        final_metrics = chunk
            print()

            self.memory.save_interaction(user_text, full_response)
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": full_response})

            return full_response, final_metrics

        except Exception as e:
            print(f"\nErreur LLM : {e}")
            return str(e), {}