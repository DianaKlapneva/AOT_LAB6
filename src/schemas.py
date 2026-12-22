from typing import Literal, Optional
from pydantic import BaseModel, Field

ClaimStatus = Literal["direct", "reported", "inferred", "disputed"]
GoldStatus = Literal["entailed", "contradicted", "both", "insufficient"]

class Document(BaseModel):
    document_id: str
    title: str
    source_type: str
    created_at: str
    author: str
    text: str

class Claim(BaseModel):
    claim_id: str
    text: str
    document_id: str
    evidence: str
    status: ClaimStatus

class Question(BaseModel):
    question_id: str
    question: str
    gold_status: GoldStatus
    gold_answer: str
    gold_evidence_ids: list[str] = Field(default_factory=list)
    gold_counterevidence_ids: list[str] = Field(default_factory=list)

class ModelAnswer(BaseModel):
    question_id: str
    status: GoldStatus
    answer: Optional[str] = None
    evidence_ids: list[str] = Field(default_factory=list)
    counterevidence_ids: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str