
import json
import pytest

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

@pytest.fixture(scope="module")
def data():
    return (load("data/documents.jsonl"),
            load("data/claims.jsonl"),
            load("data/questions.jsonl"))

def test_claim_ids_unique(data):
    _, claims, _ = data
    ids = [c["claim_id"] for c in claims]
    assert len(ids) == len(set(ids))

def test_document_ids_exist(data):
    docs, claims, _ = data
    doc_ids = {d["document_id"] for d in docs}
    for c in claims:
        assert c["document_id"] in doc_ids, c["claim_id"]

def test_evidence_verbatim(data):
    docs, claims, _ = data
    texts = {d["document_id"]: d["text"] for d in docs}
    bad = [c["claim_id"] for c in claims if c["evidence"] not in texts[c["document_id"]]]
    assert not bad, f"evidence не дословно: {bad}"

def test_gold_ids_exist(data):
    _, claims, questions = data
    ids = {c["claim_id"] for c in claims}
    for q in questions:
        for key in ("gold_evidence_ids", "gold_counterevidence_ids"):
            for cid in q.get(key, []):
                assert cid in ids, f'{q["question_id"]}: {cid}'

def test_questions_count(data):
    _, _, questions = data
    assert len(questions) == 12