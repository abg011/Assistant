from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class LearningStyle(str, Enum):
    READING = "reading"
    BUILDING = "building"
    WATCHING = "watching"
    MIXED = "mixed"


class SubgoalCategory(str, Enum):
    LEARNING = "learning"
    CAREER_ACTION = "career_action"
    PERSONAL_LOGISTICS = "personal_logistics"
    PROJECT = "project"


class SubgoalPriority(str, Enum):
    MUST_HIT = "must_hit"
    IMPORTANT = "important"
    NICE_TO_HAVE = "nice_to_have"


class SubgoalStatus(str, Enum):
    UPCOMING = "upcoming"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    MISSED = "missed"
    DEFERRED = "deferred"


class TaskType(str, Enum):
    READ = "read"
    SOLVE = "solve"
    BUILD = "build"
    REVIEW = "review"
    REFLECT = "reflect"


class TaskStatus(str, Enum):
    ASSIGNED = "assigned"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    PARTIAL = "partial"


# --- User Profile ---


class Goal(BaseModel):
    company: str = "Anthropic"
    role: str = "Software Engineer"
    timeline_days: int = 100
    start_date: date = Field(default_factory=date.today)
    target_date: Optional[date] = None


class Experience(BaseModel):
    years: Optional[int] = None
    languages: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    education: Optional[str] = None


class Availability(BaseModel):
    weekday_hours: Optional[float] = None
    weekend_hours: Optional[float] = None


class Preferences(BaseModel):
    learning_style: Optional[LearningStyle] = None
    difficulty_tolerance: Optional[int] = None


DEFAULT_DOMAINS = [
    "python",
    "systems_design",
    "ml_fundamentals",
    "llm_internals",
    "coding_interviews",
    "behavioral",
    "open_source",
    "technical_writing",
]


class UserProfile(BaseModel):
    name: str = ""
    current_goal: Optional[Goal] = None
    experience: Experience = Field(default_factory=Experience)
    availability: Availability = Field(default_factory=Availability)
    preferences: Preferences = Field(default_factory=Preferences)
    proficiency: dict[str, Optional[int]] = Field(
        default_factory=lambda: {d: None for d in DEFAULT_DOMAINS}
    )
    onboarding_complete: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# --- Topic Weightage ---


class WeightageEntry(BaseModel):
    date: date
    weights: dict[str, float]
    reason: str


class TopicWeightage(BaseModel):
    current_weights: dict[str, float] = Field(default_factory=dict)
    history: list[WeightageEntry] = Field(default_factory=list)


# --- Subgoals ---


class Subgoal(BaseModel):
    id: str
    title: str
    category: SubgoalCategory
    related_domains: list[str] = Field(default_factory=list)
    deadline_day: int
    deadline_date: date
    priority: SubgoalPriority
    status: SubgoalStatus = SubgoalStatus.UPCOMING
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    deferred_count: int = 0


# --- Daily Log ---


class TaskEntry(BaseModel):
    id: str
    type: TaskType
    domain: str
    title: str
    description: str = ""
    difficulty: int = Field(ge=1, le=5)
    status: TaskStatus = TaskStatus.ASSIGNED
    self_reported_difficulty: Optional[int] = Field(default=None, ge=1, le=5)
    self_reported_confidence: Optional[int] = Field(default=None, ge=1, le=5)
    time_spent_minutes: Optional[int] = None


class DailyLog(BaseModel):
    date: date
    day_number: int
    streak: int = 0
    tasks: list[TaskEntry] = Field(default_factory=list)
    feedback: Optional[str] = None


# --- Aggregate Progress ---


class ProgressData(BaseModel):
    daily_logs: list[DailyLog] = Field(default_factory=list)
    current_streak: int = 0
    longest_streak: int = 0
    total_tasks_completed: int = 0
    total_days_active: int = 0
