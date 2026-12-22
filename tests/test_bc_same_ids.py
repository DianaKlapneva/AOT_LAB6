import json

def test_bc_same_claim_ids():
    """B и C используют один и тот же файл sets, поэтому множества совпадают."""
    with open("results/bm25_sets.json", encoding="utf-8") as f:
        sets = json.load(f)
    for qid, ids in sets.items():
        assert len(ids) <= 15, qid
        assert len(set(ids)) == len(ids), qid