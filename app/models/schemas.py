from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


@dataclass
class Segment:
	start_s: float
	end_s: float
	title: str
	summary: str


class ProcessRequest(BaseModel):
	youtube_url: Optional[str] = None
	shorts_count: int = Field(default=7, ge=1, le=12)
	platforms: List[str] = Field(default_factory=lambda: ["facebook", "instagram", "linkedin"])


class JobStatus(BaseModel):
	job_id: str
	state: str
	message: Optional[str] = None
	progress: Optional[float] = None
	artifacts: Optional[Dict[str, Any]] = None