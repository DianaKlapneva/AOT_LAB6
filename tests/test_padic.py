import random
from src.padic import padic_distance, PATHS

def test_same_path_zero():
    assert padic_distance((0, 0, 0), (0, 0, 0)) == 0.0

def test_levels():
    assert padic_distance((0, 0, 0), (1, 0, 0)) == 1.0      # различие на a0
    assert padic_distance((0, 0, 0), (0, 1, 0)) == 1/3      # на a1
    assert padic_distance((0, 0, 0), (0, 0, 1)) == 1/9      # на a2

def test_ultrametric():
    random.seed(42)
    paths = [(random.randint(0,2), random.randint(0,2), random.randint(0,2)) for _ in range(30)]
    for x in paths:
        for y in paths:
            for z in paths:
                d_xz = padic_distance(x, z)
                d_xy = padic_distance(x, y)
                d_yz = padic_distance(y, z)
                assert d_xz <= max(d_xy, d_yz) + 1e-12

def test_paths_cover_all_claims():
    """Каждый claim из claims.jsonl имеет путь в PATHS."""
    import json
    with open("data/claims.jsonl", encoding="utf-8") as f:
        ids = [json.loads(l)["claim_id"] for l in f if l.strip()]
    for cid in ids:
        assert cid in PATHS, f"{cid} отсутствует в PATHS"