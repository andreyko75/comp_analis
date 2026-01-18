from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime


class AnalysisResponse(BaseModel):
    result: Dict[str, Any]


class HistoryItem(BaseModel):
    timestamp: datetime
    type: str  # "text", "image", "site"
    input_summary: str
    result_json: Dict[str, Any]


class HistoryResponse(BaseModel):
    items: List[HistoryItem]
    total: int
