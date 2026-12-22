from src.retrieval import BM25Retriever, load_claims

def test_bm25_max_15():
    claims = load_claims()
    r = BM25Retriever(claims)
    for q in ["токен", "Ветров", "утечка", "форум", "журнал", "аудит",
              "Ковалёва", "Соколов", "identity", "сборка", "регламент", "исключение"]:
        assert len(r.retrieve(q, k=15)) <= 15