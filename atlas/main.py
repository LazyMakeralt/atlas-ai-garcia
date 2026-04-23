import sys
import os
from atlas.llm import AtlasClient
from atlas.guardrail import AtlasGuardrails

def main():
    try:
        client = AtlasClient(timeout=60)
        guardrails = AtlasGuardrails()
    except Exception as e:
        print(f"Erreur de configuration : {e}")
        return

    print("\n" + "="*50)
    print("      ATLAS AI - SYSTÈME LOCAL SÉCURISÉ")
    print("="*50)
    print(f"Identité : {client.cfg.persona.name}")
    print(f"Modèle   : {client.cfg.model.name}")
    print("="*50)
    print("Instructions : Tapez 'exit' pour quitter.\n")

    while True:
        try:
            user_input = input("Vous > ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["exit", "quit"]:
                print(f"Fermeture d'Atlas. Au revoir !")
                break

            try:
                safe_prompt, security_events = guardrails.verify_input(user_input)
                
                if security_events:
                    for event in security_events:
                        if event == "PII_MASKED":
                            print(" [Sécurité] : Information sensible masquée.")

            except ValueError as e:
                print(f" Blocage de sécurité : {e}")
                continue


            memories = client.memory.search_relevant(safe_prompt, k=client.cfg.memory.top_k)

     
            client.chat(safe_prompt, memories)

        except KeyboardInterrupt:
            print("\nInterruption détectée. Arrêt...")
            break
        except Exception as e:
            print(f"\nErreur système : {e}")

if __name__ == "__main__":
    main()