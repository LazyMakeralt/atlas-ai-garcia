import pandas as pd
import json

def analyze():
    traces = []
    try:
        with open("traces.jsonl", "r") as f:
            for line in f:
                traces.append(json.loads(line))
    except FileNotFoundError:
        print("Aucune trace trouvée. Lancez atlas-chat d'abord.")
        return

    df = pd.DataFrame(traces)
    
    print("=== ANALYSE DES PERFORMANCES ATLAS ===")
    print(f"Nombre total d'interactions : {len(df)}")
    print(f"Latence Médiane : {df['latency_ms'].median():.2f} ms")
    print(f"Latence P95 : {df['latency_ms'].quantile(0.95):.2f} ms")
    print(f"Moyenne Tokens Prompt : {df['prompt_tokens'].mean():.1f}")
    
    # Simulation coût GPT-4o (Prix approx : 5$ / 1M tokens input)
    total_tokens = df['prompt_tokens'].sum() + df['completion_tokens'].sum()
    cost_gpt4o = (total_tokens / 1_000_000) * 5.0 
    print(f"Coût estimé si GPT-4o : {cost_gpt4o:.4f} $")

if __name__ == "__main__":
    analyze()