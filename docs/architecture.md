================================================================================
          DOCUMENT D'ARCHITECTURE TECHNIQUE : SYSTÈME ATLAS 
================================================================================

1. PRÉSENTATION GÉNÉRALE
------------------------
Atlas est une solution d'intelligence artificielle locale basée sur le paradigme 
RAG (Retrieval-Augmented Generation). Le système est conçu pour offrir une 
assistance métier souveraine en s'appuyant sur le modèle Llama 3.2, tout en 
garantissant la persistance des connaissances via une base vectorielle.

2. COMPOSANTS DU SYSTÈME
------------------------
* MOTEUR D'INFÉRENCE (Ollama) : 
  Exécute le modèle Llama 3.2:3b. Il gère les calculs lourds de prédiction 
  de texte en local.

* COUCHE DE PERSISTANCE (ChromaDB) : 
  Base de données vectorielle stockant l'historique des échanges. Elle permet 
  la récupération de contexte (Retrieval) par similarité sémantique.

* ORCHESTRATEUR (Python/AtlasClient) : 
  Cœur logique du système. Il assure la médiation entre l'utilisateur, 
  le système de sécurité, la mémoire et le LLM.

* CONFIGURATION (YAML/Pydantic) : 
  Structure externe pilotant le comportement du système sans modification 
  du code source (Température, Persona, Guardrails).

3. DÉCISIONS D'ARCHITECTURE (ADR)
---------------------------------
* EMPLACEMENT DU SYSTEM PROMPT : 
  Décision : Intégration dans le code applicatif (via config YAML).
  Raison : Permet une manipulation dynamique du contexte (injection de la date, 
  du nom de l'utilisateur et des documents récupérés) impossible dans un 
  Modelfile statique.

* GESTION DE LA CONFIGURATION : 
  Décision : Validation par schéma Pydantic.
  Raison : Garantit l'intégrité des paramètres au démarrage de l'application 
  et évite les comportements erratiques du LLM dus à des réglages invalides.

* SÉCURITÉ (GUARDRAILS) : 
  Décision : Filtrage "Pre-Inference".
  Raison : Analyse les entrées utilisateur avant qu'elles n'atteignent le modèle 
  pour bloquer les thématiques interdites et anonymiser les données sensibles.

4. FLUX DE TRAITEMENT (PIPELINE)
--------------------------------


1. RÉCEPTION : Capture de l'input utilisateur via la CLI.
2. SÉCURISATION : Analyse par AtlasGuardrails (détection PII / Thèmes bloqués).
3. RÉCUPÉRATION : Recherche des 'k' souvenirs les plus pertinents dans ChromaDB.
4. AUGMENTATION : Assemblage du prompt (System Prompt + Contexte + Question).
5. GÉNÉRATION : Inférence par le modèle via l'API Ollama.
6. STOCKAGE : Indexation de la nouvelle interaction pour enrichir la mémoire.

5. SPÉCIFICATIONS TECHNIQUES
----------------------------
- Langage : Python 3.10+
- Modèle LLM : Llama 3.2 3B (via Ollama)
- Base Vectorielle : ChromaDB (Vector Store)
- Format de Config : YAML 1.2
- Validation : Pydantic V2

