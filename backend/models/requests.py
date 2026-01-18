from pydantic import BaseModel, HttpUrl
from typing import Optional


class TextAnalysisRequest(BaseModel):
    text: str
    context: Optional[str] = None


class SiteAnalysisRequest(BaseModel):
    url: str
