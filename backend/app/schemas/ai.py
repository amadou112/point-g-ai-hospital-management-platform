from pydantic import BaseModel


class AIInsight(BaseModel):
    id: str
    severity: str  # info | warning | critical
    title: str
    detail: str


class AIInsightsResponse(BaseModel):
    insights: list[AIInsight]
    generated_at: str
