from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, List
from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    OVERDUE = "overdue"

class TaskCategory(Enum):
    GENERAL = "general"
    DAILY = "daily"
    MONTHLY = "monthly"
    FINANCE = "finance"
    DISCIPLINE = "discipline"
    REWARDS = "rewards"

@dataclass
class QualityPoints:
    quality: str
    points: int

@dataclass
class Task:
    uid: str
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.PENDING
    calendar_name: str = ""
    category: TaskCategory = TaskCategory.GENERAL
    xp_reward: int = 0
    priority: int = 5
    due_date: Optional[date] = None
    completed_at: Optional[datetime] = None
    created_date: date = field(default_factory=date.today)
    quality_points: List[QualityPoints] = field(default_factory=list)
