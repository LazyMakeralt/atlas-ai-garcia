import re
from atlas.config_loader import load_config

class AtlasGuardrails:
    def __init__(self):
        self.global_cfg = load_config()
        self.config = self.global_cfg.guardrails

    def verify_input(self, text: str):
        log_events = []
        safe_text = text

        if not self.config.enabled:
            return text, []

        for word in self.config.blocked_topics:
            if word in text.lower():
                log_events.append(f"TOPIC_BLOCKED: {word}")
                raise ValueError(f"Sujet interdit détecté : {word}")

        card_pattern = r'\b(?:\d{4}[ -]?){3}\d{4}\b'
        if re.search(card_pattern, text):
            safe_text = re.sub(card_pattern, "[CARTE_BANCAIRE_MASQUÉE]", text)
            log_events.append("PII_MASKED")

        max_words = 150 
        if len(text.split()) > max_words:
            log_events.append("LENGTH_EXCEEDED")
            raise ValueError(f"Message trop long (max {max_words} mots)")

        return safe_text, log_events