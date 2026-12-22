import json
from rank_bm25 import BM25Okapi

def load_claims(path="data/claims.jsonl"):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

def tokenize(text):
    return text.lower().replace("—", " ").split()

class BM25Retriever:
    def __init__(self, claims):
        self.claims = claims
        self.ids = [c["claim_id"] for c in claims]
        corpus = [tokenize(c["text"] + " " + c["evidence"]) for c in claims]
        self.bm25 = BM25Okapi(corpus)

    def retrieve(self, query, k=15):
        scores = self.bm25.get_scores(tokenize(query))
        # детерминированный порядок: по убыванию score, при равенстве — по claim_id
        ranked = sorted(zip(self.ids, scores), key=lambda x: (-x[1], x[0]))
        return [cid for cid, _ in ranked[:k]]


if __name__ == "__main__":
    import json, os
    claims = load_claims()
    r = BM25Retriever(claims)
    with open("data/questions.jsonl", encoding="utf-8") as f:
        questions = [json.loads(l) for l in f if l.strip()]
    os.makedirs("results", exist_ok=True)
    sets = {q["question_id"]: r.retrieve(q["question"], k=15) for q in questions}
    with open("results/bm25_sets.json", "w", encoding="utf-8") as f:
        json.dump(sets, f, ensure_ascii=False, indent=2)
    print(f"Сохранено {len(sets)} наборов")