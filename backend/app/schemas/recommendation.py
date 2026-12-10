from typing import List
from pydantic import BaseModel

from app.schemas.search import RankedJobResult


class RecommendationsResponse(BaseModel):
    total: int
    based_on: List[str]
    recommendations: List[RankedJobResult]
