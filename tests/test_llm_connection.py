import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.llm import call_llm

ans, raw, meta = call_llm(
    question="Во сколько сборка появилась на форуме?",
    context="C02: Сборка появилась на внешнем форуме 12.03.2026 в 18:30",
    question_id="Q01",
)
print("meta:", meta)
print("raw:", raw[:300])
print("parsed:", ans.model_dump() if ans else None)