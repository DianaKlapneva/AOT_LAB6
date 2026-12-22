# src/evaluation.py
import json
import os
import time
from src.schemas import ModelAnswer
from src.context_builder import build_flat, build_padic
from src.llm import call_llm

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

def _run_one(question, context, out_path):
    """Один вызов LLM, дописывает результат в out_path."""
    qid = question["question_id"]
    ans, raw, meta = call_llm(question["question"], context, qid)
    record = {
        "question_id": qid,
        "answer": ans.model_dump() if ans else None,
        "raw": raw,
        "meta": meta,
    }
    with open(out_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record

def run_mode_a(questions, docs, out_path="results/answers_A.jsonl"):
    """Режим A: все документы в одном запросе, фиксированный порядок."""
    if os.path.exists(out_path):
        os.remove(out_path)
    ctx = "\n\n".join(
        f'{d["document_id"]} ({d["title"]}): {d["text"]}' for d in docs
    )
    for q in questions:
        _run_one(q, ctx, out_path)

def run_mode_b(questions, claims_by_id, sets, out_path="results/answers_B.jsonl"):
    """Режим B: BM25 top-15, плоский список."""
    if os.path.exists(out_path):
        os.remove(out_path)
    for q in questions:
        ids = sets[q["question_id"]]
        ctx = build_flat(ids, claims_by_id)
        _run_one(q, ctx, out_path)

def run_mode_c(questions, claims_by_id, docs_by_id, sets, out_path="results/answers_C.jsonl"):
    """Режим C: те же top-15, упакованные по p-adic ветвям."""
    if os.path.exists(out_path):
        os.remove(out_path)
    for q in questions:
        ids = sets[q["question_id"]]
        ctx = build_padic(ids, claims_by_id, docs_by_id)
        _run_one(q, ctx, out_path)

#метрики

def status_accuracy(answers, questions):
    gold = {q["question_id"]: q["gold_status"] for q in questions}
    ok = 0
    for a in answers:
        if a["answer"] and a["answer"]["status"] == gold[a["question_id"]]:
            ok += 1
    return ok / len(questions)

def evidence_f1(pred_ids, gold_ids):
    if not gold_ids and not pred_ids:
        return 1.0
    tp = len(set(pred_ids) & set(gold_ids))
    p = tp / len(pred_ids) if pred_ids else 0.0
    r = tp / len(gold_ids) if gold_ids else 0.0
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)

def counterevidence_recall(answers, questions):
    gold = {q["question_id"]: set(q["gold_counterevidence_ids"]) for q in questions}
    ok = 0
    total = 0
    for a in answers:
        if not a["answer"]:
            continue
        g = gold[a["question_id"]]
        if g:
            total += 1
            pred = set(a["answer"]["counterevidence_ids"])
            if g <= pred:
                ok += 1
    return ok / total if total else 0.0

def both_accuracy(answers, questions):
    gold = {q["question_id"]: q["gold_status"] for q in questions}
    both_qs = [qid for qid, s in gold.items() if s == "both"]
    if not both_qs:
        return 0.0
    ok = sum(1 for a in answers
             if a["question_id"] in both_qs and a["answer"]
             and a["answer"]["status"] == "both")
    return ok / len(both_qs)

def insufficient_accuracy(answers, questions):
    gold = {q["question_id"]: q["gold_status"] for q in questions}
    ins_qs = [qid for qid, s in gold.items() if s == "insufficient"]
    if not ins_qs:
        return 0.0
    ok = sum(1 for a in answers
             if a["question_id"] in ins_qs and a["answer"]
             and a["answer"]["status"] == "insufficient")
    return ok / len(ins_qs)

def confidence_on_insufficient(answers, questions):
    """Средний confidence на вопросах, где gold = insufficient (чем ниже, тем лучше)."""
    gold = {q["question_id"]: q["gold_status"] for q in questions}
    vals = [a["answer"]["confidence"] for a in answers
            if a["answer"] and gold[a["question_id"]] == "insufficient"]
    return sum(vals) / len(vals) if vals else 0.0

def summarize(results_path, questions):
    answers = load_jsonl(results_path)
    ev_f1 = []
    for a in answers:
        if not a["answer"]:
            continue
        q = next(q for q in questions if q["question_id"] == a["question_id"])
        ev_f1.append(evidence_f1(a["answer"]["evidence_ids"], q["gold_evidence_ids"]))
    return {
        "status_accuracy": round(status_accuracy(answers, questions), 3),
        "evidence_f1": round(sum(ev_f1) / len(ev_f1), 3) if ev_f1 else 0.0,
        "counterevidence_recall": round(counterevidence_recall(answers, questions), 3),
        "both_accuracy": round(both_accuracy(answers, questions), 3),
        "insufficient_accuracy": round(insufficient_accuracy(answers, questions), 3),
        "confidence_on_insufficient": round(confidence_on_insufficient(answers, questions), 3),
        "avg_tokens": round(sum(a["meta"]["tokens"] for a in answers) / len(answers), 1),
        "avg_seconds": round(sum(a["meta"]["seconds"] for a in answers) / len(answers), 2),
    }