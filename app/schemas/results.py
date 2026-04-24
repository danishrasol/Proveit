from typing import List

from pydantic import BaseModel


class ResultsOut(BaseModel):
    total_sent: int
    total_opened: int
    total_replies: int
    reply_rate: float
    open_rate: float
    baseline_comparison: str
    next_steps: List[str]
    proof_text: str
