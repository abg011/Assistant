from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from .models import (
    DailyLog,
    ProgressData,
    Subgoal,
    TopicWeightage,
    UserProfile,
)

DATA_DIR = Path(__file__).parent.parent / "data"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _serialize(obj: object) -> object:
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    raise TypeError(f"Cannot serialize {type(obj)}")


def _write_json(path: Path, data: dict) -> None:
    _ensure_data_dir()
    path.write_text(json.dumps(data, indent=2, default=_serialize))


def _read_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text())


# --- User Profile ---

PROFILE_PATH = DATA_DIR / "profile.json"


def load_profile() -> Optional[UserProfile]:
    data = _read_json(PROFILE_PATH)
    if data is None:
        return None
    return UserProfile.model_validate(data)


def save_profile(profile: UserProfile) -> None:
    profile.updated_at = datetime.now()
    if profile.created_at is None:
        profile.created_at = profile.updated_at
    _write_json(PROFILE_PATH, profile.model_dump())


# --- Topic Weightage ---

WEIGHTAGE_PATH = DATA_DIR / "weightage.json"


def load_weightage() -> TopicWeightage:
    data = _read_json(WEIGHTAGE_PATH)
    if data is None:
        return TopicWeightage()
    return TopicWeightage.model_validate(data)


def save_weightage(weightage: TopicWeightage) -> None:
    _write_json(WEIGHTAGE_PATH, weightage.model_dump())


# --- Subgoals ---

SUBGOALS_PATH = DATA_DIR / "subgoals.json"


def load_subgoals() -> list[Subgoal]:
    data = _read_json(SUBGOALS_PATH)
    if data is None:
        return []
    return [Subgoal.model_validate(sg) for sg in data]


def save_subgoals(subgoals: list[Subgoal]) -> None:
    _write_json(SUBGOALS_PATH, [sg.model_dump() for sg in subgoals])


def add_subgoal(subgoal: Subgoal) -> None:
    subgoals = load_subgoals()
    subgoals.append(subgoal)
    save_subgoals(subgoals)


def update_subgoal(subgoal_id: str, updates: dict) -> Optional[Subgoal]:
    subgoals = load_subgoals()
    for i, sg in enumerate(subgoals):
        if sg.id == subgoal_id:
            updated = sg.model_copy(update=updates)
            subgoals[i] = updated
            save_subgoals(subgoals)
            return updated
    return None


# --- Progress / Daily Logs ---

PROGRESS_PATH = DATA_DIR / "progress.json"


def load_progress() -> ProgressData:
    data = _read_json(PROGRESS_PATH)
    if data is None:
        return ProgressData()
    return ProgressData.model_validate(data)


def save_progress(progress: ProgressData) -> None:
    _write_json(PROGRESS_PATH, progress.model_dump())


def get_today_log() -> Optional[DailyLog]:
    progress = load_progress()
    today = date.today()
    for log in progress.daily_logs:
        if log.date == today:
            return log
    return None


def ensure_today_log() -> DailyLog:
    """Guarantee a DailyLog exists for today and is persisted.

    Called on session start so `progress.json` is created up-front and the
    file's existence isn't dependent on the LLM successfully invoking a tool.
    """
    today_log = get_today_log()
    if today_log is not None:
        return today_log

    profile = load_profile()
    day_number = 1
    if profile and profile.current_goal and profile.current_goal.start_date:
        day_number = (date.today() - profile.current_goal.start_date).days + 1

    today_log = DailyLog(date=date.today(), day_number=day_number)
    save_daily_log(today_log)
    return today_log


def save_daily_log(log: DailyLog) -> None:
    progress = load_progress()
    today = date.today()

    replaced = False
    for i, existing in enumerate(progress.daily_logs):
        if existing.date == today:
            progress.daily_logs[i] = log
            replaced = True
            break

    if not replaced:
        progress.daily_logs.append(log)

    _recalculate_streaks(progress)
    save_progress(progress)


def _recalculate_streaks(progress: ProgressData) -> None:
    if not progress.daily_logs:
        progress.current_streak = 0
        progress.longest_streak = 0
        progress.total_days_active = 0
        progress.total_tasks_completed = 0
        return

    sorted_logs = sorted(progress.daily_logs, key=lambda l: l.date)
    active_dates = {
        log.date
        for log in sorted_logs
        if any(t.status.value == "completed" for t in log.tasks)
    }

    progress.total_days_active = len(active_dates)
    progress.total_tasks_completed = sum(
        sum(1 for t in log.tasks if t.status.value == "completed")
        for log in sorted_logs
    )

    streak = 0
    current = date.today()
    while current in active_dates:
        streak += 1
        current = date.fromordinal(current.toordinal() - 1)

    progress.current_streak = streak
    progress.longest_streak = max(progress.longest_streak, streak)

    for log in sorted_logs:
        log.streak = 0
    if sorted_logs:
        s = 0
        for i, log in enumerate(sorted_logs):
            if log.date in active_dates:
                if i == 0:
                    s = 1
                else:
                    prev_date = sorted_logs[i - 1].date
                    if (log.date.toordinal() - prev_date.toordinal()) == 1 and prev_date in active_dates:
                        s += 1
                    else:
                        s = 1
            else:
                s = 0
            log.streak = s


def get_progress_summary() -> dict:
    progress = load_progress()
    profile = load_profile()

    day_number = 0
    if profile and profile.current_goal and profile.current_goal.start_date:
        day_number = (date.today() - profile.current_goal.start_date).days + 1

    recent_logs = sorted(progress.daily_logs, key=lambda l: l.date, reverse=True)[:7]

    return {
        "day_number": day_number,
        "current_streak": progress.current_streak,
        "longest_streak": progress.longest_streak,
        "total_days_active": progress.total_days_active,
        "total_tasks_completed": progress.total_tasks_completed,
        "recent_activity": [
            {
                "date": log.date.isoformat(),
                "tasks_assigned": len(log.tasks),
                "tasks_completed": sum(
                    1 for t in log.tasks if t.status.value == "completed"
                ),
            }
            for log in recent_logs
        ],
    }
