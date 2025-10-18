from pydantic import BaseModel, Field
from typing import Optional, Dict, Literal


class TtsRequest(BaseModel):
    text: str = Field(min_length=1)
    language: Optional[str] = Field(default="vi")
    voice: Optional[str] = None
    emotion: Optional[str] = None
    speed: Optional[float] = Field(default=1.0, ge=0.5, le=2.0)
    pitch: Optional[float] = Field(default=0.0, ge=-0.5, le=0.5)
    style: Optional[str] = None
    output_format: Optional[Literal["mp3", "wav", "ogg", "flac"]] = "mp3"


class TtsResponse(BaseModel):
    url: str
    duration: float
    metadata: Dict[str, str | float]


