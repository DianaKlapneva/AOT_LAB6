
import json, os
from src.retrieval import BM25Retriever, load_claims

claims = load_claims()
r = BM25Retriever(claims)
questions = [json.loads(l) for l in open("data/questions.jsonl", encoding="utf-8") if l.strip()]

os.makedirs("results", exist_ok=True)
sets = {}
for q in questions:
    sets[q["question_id"]] = r.retrieve(q["question"], k=15)

with open("results/bm25_sets.json", "w", encoding="utf-8") as f:
    json.dump(sets, f, ensure_ascii=False, indent=2)

print(f"Сохранено {len(sets)} наборов по 15 claim_id")