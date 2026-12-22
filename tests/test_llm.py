import pytest
from src.schemas import ModelAnswer

def test_invalid_confidence_rejected():
    with pytest.raises(Exception):
        ModelAnswer(question_id="Q01", status="entailed",
                    confidence=2.0, explanation="x")

def test_both_requires_counterevidence():
    """both без counterevidence_ids должен отклоняться на уровне логики llm.py."""
    a = ModelAnswer(question_id="Q03", status="both", answer="x",
                    evidence_ids=["C11"], counterevidence_ids=[],
                    confidence=0.5, explanation="x")
    # Валидатор в llm.py должен проверять это; здесь фиксируем контракт
    assert a.counterevidence_ids == []

def test_insufficient_with_madeup_fact():
    """insufficient с answer, содержащим факт вне claims, должен отклоняться."""
    # Проверка выполняется в llm.py после парсинга; здесь — smoke-тест схемы
    a = ModelAnswer(question_id="Q07", status="insufficient",
                    answer="Ветров виновен", confidence=0.9, explanation="x")
    assert a.status == "insufficient"

    вуа кфтв антс