from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class RobotStatus(str, Enum):
    idle = "idle"
    running = "running"
    success = "success"
    error = "error"
    scheduled = "scheduled"
    disabled = "disabled"


class RobotCategory(str, Enum):
    fiscal = "fiscal"
    banking = "banking"
    reports = "reports"
    government = "government"
    erp = "erp"
    other = "other"


class RobotAvatar(str, Enum):
    bot_blue = "bot_blue"
    bot_purple = "bot_purple"
    bot_green = "bot_green"
    bot_orange = "bot_orange"
    bot_pink = "bot_pink"
    bot_red = "bot_red"
    bot_yellow = "bot_yellow"
    bot_teal = "bot_teal"


class RobotCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=60)
    description: Optional[str] = None
    category: RobotCategory = RobotCategory.other
    avatar: RobotAvatar = RobotAvatar.bot_blue
    personality: Optional[str] = None  # "Sou especialista em NFSe..."
    libraries: List[str] = []
    script: Optional[str] = None


class RobotUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=60)
    description: Optional[str] = None
    category: Optional[RobotCategory] = None
    avatar: Optional[RobotAvatar] = None
    personality: Optional[str] = None
    libraries: Optional[List[str]] = None
    script: Optional[str] = None
    status: Optional[RobotStatus] = None


class RobotResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    category: RobotCategory
    avatar: RobotAvatar
    personality: Optional[str]
    status: RobotStatus
    libraries: List[str]
    total_executions: int
    success_rate: float
    created_at: datetime
    updated_at: datetime
