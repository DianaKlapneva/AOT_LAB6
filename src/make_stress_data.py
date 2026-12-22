# scripts/make_stress_data.py
import json
import random

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

def save(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

docs = load("data/documents.jsonl")
claims = load("data/claims.jsonl")

# Тест 1: перестановка документов, seed=42
random.seed(42)
save("data/documents_shuffled.jsonl", random.sample(docs, len(docs)))

# Тест 2: удаление посылки. Для Q03/Q04 удаляем C11 (выдача токена).
save("data/claims_minus_C11.jsonl",
     [c for c in claims if c["claim_id"] != "C11"])

# Тест 3: добавление противоречия
contradiction = {
    "claim_id": "C99",
    "text": "Свидетель X утверждает, что видел Ветрова у сервера в 10:00 12.03.2026",
    "document_id": "D05",
    "evidence": "10:00:00 identity_service system OK сбой устранён",
    "status": "reported"
}
save("data/claims_plus_contradiction.jsonl", claims + [contradiction])

print("Созданы: documents_shuffled.jsonl, claims_minus_C11.jsonl, claims_plus_contradiction.jsonl")