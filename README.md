# Projet ATLAS : Assistant IA Local et Persistant

## 1. Présentation du Projet
ATLAS est un assistant conversationnel "On-Premise" conçu pour garantir une confidentialité totale des données. Contrairement aux IA classiques (ChatGPT, Claude), ATLAS fonctionne intégralement sur la machine de l'utilisateur. 

L'objectif est de fournir un collaborateur capable de :
1. Maintenir une conversation fluide (mémoire de session).
2. Se souvenir d'informations critiques sur le long terme (mémoire persistante).
3. Garantir qu'aucune donnée ne quitte le réseau de l'entreprise.

---

## 2. Architecture Technique
Le projet repose sur une stack Python moderne spécialisée dans l'IA générative :

* **Langage :** Python 3.10+
* **Moteur d'Inférence :** [Ollama](https://ollama.com/) (Serveur local de LLM).
* **Modèle de Langage :** Llama 3.2 (3B) - équilibre optimal entre performance et légèreté.
* **Base de Données Vectorielle :** [ChromaDB](https://www.trychroma.com/) (Stockage et recherche sémantique).
* **Communication :** API REST via la bibliothèque `requests`.

## 4. Installation et Utilisation

### Prérequis
* Avoir installé [Ollama](https://ollama.com/).
* Télécharger le modèle : `ollama run llama3.2:3b`.

## Installation
1.  Cloner le répertoire.
2.  Créer un environnement virtuel :
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # Windows : .venv\Scripts\activate
    ```
3.  Installer le projet en mode éditable :
    ```bash
    pip install -e .
    ```

## 3. Détails des Sprints

### Sprint 1 : Fondations et Communication Temps Réel
L'objectif était de créer l'interface de base et d'assurer une communication fluide avec le modèle.
* **Client LLM :** Développement d'une classe `AtlasClient` pour piloter l'API Ollama.
* **Streaming (Flux) :** Implémentation du rendu en temps réel. Le texte s'affiche au fur et à mesure de sa génération pour une expérience utilisateur naturelle.
* **Mémoire Courte :** Gestion d'un historique de conversation (`messages`) renvoyé à chaque requête pour conserver le contexte du dialogue actuel.

### Sprint 2 : Mémoire Long Terme (RAG)
L'objectif était de briser la barrière de l'amnésie des modèles d'IA après un redémarrage.
* **Persistance :** Intégration de ChromaDB pour sauvegarder les échanges sur le disque (`./data/memory`).
* **RAG (Retrieval-Augmented Generation) :** * **Stockage :** Chaque paire Question/Réponse est transformée en vecteur (embedding).
    * **Récupération :** À chaque nouvelle question, le système interroge la base de données pour retrouver les 3 souvenirs les plus pertinents.
* **Injection de Contexte :** Les souvenirs retrouvés sont injectés dans le "System Prompt", permettant à l'IA de dire : "Je me souviens que vous m'avez parlé du projet X hier".


## Sprint 3 — Observer & Gouverner (Option A)

### Objectif
Mettre en place une couche de protection (Guardrails) et un système d'observabilité (Monitoring) pour garantir la sécurité des données et analyser les performances du système en local.

### Architecture du Monitoring (Voie A)
Pour garantir une confidentialité totale, Atlas utilise un système de monitoring **JSONL local** au lieu d'une solution cloud.
- **Livrable** : Un décorateur Python `@traced` qui intercepte les appels LLM.
- **Métriques capturées** :
    - `timestamp` : Date et heure de l'interaction.
    - `latency_ms` : Temps de réponse total du système.
    - `prompt_tokens` / `completion_tokens` : Consommation précise via les métadonnées Ollama.
    - `memory_hits` : Nombre de documents récupérés dans la base vectorielle.
    - `user_message` : Message utilisateur (filtré/masqué pour conformité RGPD).

### Gouvernance & Guardrails
Le module `atlas/guardrail.py` agit comme un pare-feu avant l'envoi au LLM. Il applique 4 règles configurables via `config.yaml` :
1. **Masquage PII** : Détection de numéros de carte bancaire par Regex et remplacement par `[CARTE_BANCAIRE_MASQUÉE]`.
2. **Filtrage Thématique** : Blocage des sujets sensibles (Politique, Religion, Hack, etc.).
3. **Limitation de Flux** : Refus des requêtes dépassant 150 mots pour optimiser la latence CPU.
4. **Audit Log** : Chaque événement de sécurité est consigné dans les traces.

### Analyse des Performances
Un script `scripts/analyze_traces.py` permet d'extraire les statistiques clés à partir des logs :
- **Latence P95** : Analyse des goulots d'étranglement.
- **Économie de Coûts** : Comparaison du coût local gratuit vs coût théorique GPT-4o.
- **Pivot Technique** : Suite aux analyses de latence (moyenne 22s), passage du modèle `llama3.2:3b` vers `llama3.2:1b` (gain de performance de ~75%).

## Tests Unitaires
La robustesse des Guardrails est validée par une suite de tests automatisés :
```bash
 python -m pytest tests/test_guardrails.py
```


## Sprint 4 : 

**Questions à trancher** dans votre équipe :
- Le system prompt doit-il vivre dans le Modelfile ou dans le code applicatif ? Pourquoi ?
    Dans le modelFile pour éviter de polluer le code, c'est plus simple pour modifier la config 
- Quel impact si un utilisateur change la config YAML mais pas le Modelfile ?
il peut y avoir des conflits le model peut confondre par exemple si dans le yaml on lui dis de parler den anglais mais qu'on ne change pas dans le modelfile il peut se perdre
- Votre CLI doit-elle pointer vers `atlas` ou vers `llama3.2:3b` + system prompt côté code ?

