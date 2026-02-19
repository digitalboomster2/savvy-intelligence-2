from pydantic import BaseModel
from typing import List


class InputData(BaseModel):
    features: List[float]


class OutputData(BaseModel):
    ready: bool
    score: float
