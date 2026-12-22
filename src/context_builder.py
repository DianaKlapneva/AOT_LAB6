from collections import defaultdict
from src.schemas import Claim
from src.padic import path_of

BRANCH_TITLES = {
    (0, 0, 0): "системные подтверждённые факты (до события)",
    (0, 0, 1): "системные подтверждённые факты (во время)",
    (0, 0, 2): "системные подтверждённые факты (после/неизвестно)",
    (1, 1, 1): "сообщения свидетелей (во время)",
    (1, 2, 1): "спорные свидетельства (во время)",
    (2, 0, 0): "правила/интерпретации",
}

def build_flat(claim_ids, claims_by_id: dict[str, Claim]) -> str:
    lines = []
    for cid in claim_ids:
        c = claims_by_id[cid]
        lines.append(f"{cid}: {c.text}")
    return "\n".join(lines)

def build_padic(claim_ids, claims_by_id: dict[str, Claim], docs_by_id) -> str:
    branches = defaultdict(list)
    for cid in claim_ids:
        branches[path_of(claims_by_id[cid])].append(cid)
    out = []
    for path in sorted(branches):
        title = BRANCH_TITLES.get(path, "прочее")
        out.append(f"ВЕТВЬ [{path[0]},{path[1]},{path[2]}] — {title}")
        # внутри ветви — по created_at документа, при равенстве — claim_id
        def key(cid):
            c = claims_by_id[cid]
            return (docs_by_id[c.document_id].created_at, cid)
        for cid in sorted(branches[path], key=key):
            out.append(f"{cid}: {claims_by_id[cid].text}")
        out.append("")
    return "\n".join(out)