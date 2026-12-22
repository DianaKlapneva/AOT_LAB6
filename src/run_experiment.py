# scripts/run_experiment.py
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.schemas import Document, Claim, Question
from src.evaluation import run_mode_a, run_mode_b, run_mode_c, summarize, load_jsonl

os.makedirs("results", exist_ok=True)

def parse_docs(rows):
    return [Document(**r).model_dump() for r in rows]

def parse_claims(rows):
    return {r["claim_id"]: Claim(**r) for r in rows}

def parse_questions(rows):
    return [Question(**r).model_dump() for r in rows]

# -------- Основной прогон A/B/C --------
docs_raw = load_jsonl("data/documents.jsonl")
claims_raw = load_jsonl("data/claims.jsonl")
questions_raw = load_jsonl("data/questions.jsonl")

docs = parse_docs(docs_raw)
claims_by_id = parse_claims(claims_raw)
docs_by_id = {d["document_id"]: Document(**d) for d in docs_raw}
questions = parse_questions(questions_raw)

with open("results/bm25_sets.json", encoding="utf-8") as f:
    sets = json.load(f)

print("Режим A (полный контекст)...")
run_mode_a(questions, docs)

print("Режим B (BM25 flat)...")
run_mode_b(questions, claims_by_id, sets)

print("Режим C (p-adic)...")
run_mode_c(questions, claims_by_id, docs_by_id, sets)

# -------- Метрики --------
metrics = {}
for mode in ["A", "B", "C"]:
    metrics[mode] = summarize(f"results/answers_{mode}.jsonl", questions)

with open("results/metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, ensure_ascii=False, indent=2)

print("\nМетрики:")
for mode, m in metrics.items():
    print(f"  {mode}: accuracy={m['status_accuracy']}, "
          f"ev_f1={m['evidence_f1']}, tokens={m['avg_tokens']}")