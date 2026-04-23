import pytest
from atlas.guardrail import AtlasGuardrails

def test_pii_masking():
    gd = AtlasGuardrails()
    text = "Ma carte est le 4532 0151 1283 0366"
    safe, logs = gd.verify_input(text)
    assert "[CARTE_BANCAIRE_MASQUÉE]" in safe
    assert "PII_MASKED" in logs

def test_forbidden_topics():
    gd = AtlasGuardrails()
    with pytest.raises(ValueError, match="Sujet interdit"):
        gd.verify_input("Que penses-tu de la politique ?")

def test_length_limit():
    gd = AtlasGuardrails()
    long_text = "mot " * 200
    with pytest.raises(ValueError, match="Message trop long"):
        gd.verify_input(long_text)