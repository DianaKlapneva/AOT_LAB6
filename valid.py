import json

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

docs = {d["document_id"]: d["text"] for d in load_jsonl("data/documents.jsonl")}
claims = load_jsonl("data/claims.jsonl")
questions = load_jsonl("data/questions.jsonl")

errors = []

# 1. Уникальность claim_id
ids = [c["claim_id"] for c in claims]
if len(ids) != len(set(ids)):
    errors.append("claim_id не уникальны")

# 2. document_id существует
for c in claims:
    if c["document_id"] not in docs:
        errors.append(f'{c["claim_id"]}: document_id {c["document_id"]} не найден')

# 3. evidence дословно входит в документ
for c in claims:
    doc = docs.get(c["document_id"], "")
    if c["evidence"] not in doc:
        errors.append(f'{c["claim_id"]}: evidence не дословно в {c["document_id"]}\n   evidence: {c["evidence"]!r}')

# 4. gold_evidence_ids / gold_counterevidence_ids существуют
for q in questions:
    for key in ("gold_evidence_ids", "gold_counterevidence_ids"):
        for cid in q.get(key, []):
            if cid not in ids:
                errors.append(f'{q["question_id"]}: {key} ссылается на несуществующий {cid}')

if errors:
    print(f"Найдено {len(errors)} ошибок:\n")
    for e in errors:
        print(" -", e)
else:
    print("OK: все проверки пройдены")