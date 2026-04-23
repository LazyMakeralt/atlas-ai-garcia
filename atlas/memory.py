import chromadb
import uuid
import os

class AtlasMemory:
    def __init__(self, path="./data/memory"):
        if not os.path.exists(path):
            os.makedirs(path)
            
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection("conversations")

    def save_interaction(self, user_text, assistant_text):
        """Stocke une interaction sous forme de document vectorisé."""
        content = f"Question: {user_text}\nRéponse: {assistant_text}"
        
        self.collection.add(
            documents=[content],
            ids=[str(uuid.uuid4())], 
            metadatas=[{"source": "chat_history"}]
        )

    def search_relevant(self, query, k=3):
        """Recherche les souvenirs les plus proches sémantiquement."""
        results = self.collection.query(
            query_texts=[query],
            n_results=k
        )
        return results['documents'][0] if results['documents'] else []