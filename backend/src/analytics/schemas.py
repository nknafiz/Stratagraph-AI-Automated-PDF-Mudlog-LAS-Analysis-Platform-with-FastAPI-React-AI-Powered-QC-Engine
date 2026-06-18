from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime


class ScoreTrend(BaseModel):
    date: str
    avg_score: float
    total_reports: int
    pass_rate: float


class FailRateByCheck(BaseModel):
    check_name: str
    category: str
    total_runs: int
    fail_count: int
    fail_rate: float


class AnalyticsSummary(BaseModel):
    total_reports: int
    avg_score: float
    pass_rate: float
    fail_rate: float
    review_rate: float
    total_checks_run: int
