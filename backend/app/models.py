from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class SessionCreateReq(BaseModel):
    interview_type: Optional[str] = "technical"
    question: Optional[str] = "Tell me about your experience with system design"

class SessionCreateResp(BaseModel):
    session_id: str
    interview_type: str
    question: str
    created_at: datetime

class ScoresModel(BaseModel):
    communication: int
    content: int
    confidence: int
    technical_depth: int

class ReportModel(BaseModel):
    transcript: str
    scores: ScoresModel
    feedback: List[str]
    metadata: dict
    analysis_time: float

class AnalysisResultModel(BaseModel):
    session_id: str
    report: ReportModel
    status: str
