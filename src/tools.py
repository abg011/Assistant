"""Tool definitions for the LLM and handlers to execute them."""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime, timedelta
from typing import Any

from . import storage
from .models import (
    DailyLog,
    Goal,
    Subgoal,
    SubgoalCategory,
    SubgoalPriority,
    SubgoalStatus,
    TaskEntry,
    TaskStatus,
    TaskType,
    TopicWeightage,
    UserProfile,
    WeightageEntry,
)
from .file_input import read_file
from .scoring import (
    calculate_adaptive_difficulty,
    calculate_initial_weightage,
    calculate_proficiency_update,
)

# --- Tool Definitions (OpenAI function calling format) ---

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "save_profile",
            "description": "Save or update the user profile. Call this during onboarding to persist answers and after any profile changes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "goal_company": {"type": "string"},
                    "goal_role": {"type": "string"},
                    "goal_timeline_days": {"type": "integer"},
                    "experience_years": {"type": "integer"},
                    "experience_languages": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "experience_domains": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "education": {"type": "string"},
                    "weekday_hours": {"type": "number"},
                    "weekend_hours": {"type": "number"},
                    "learning_style": {
                        "type": "string",
                        "enum": ["reading", "building", "watching", "mixed"],
                    },
                    "difficulty_tolerance": {"type": "integer", "minimum": 1, "maximum": 5},
                    "proficiency": {
                        "type": "object",
                        "description": "Domain proficiency scores (1-5). Keys are domain names.",
                    },
                    "onboarding_complete": {"type": "boolean"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_weightage",
            "description": "Save topic weight distribution. Weights must sum to 100. Call after onboarding and during weekly rebalancing.",
            "parameters": {
                "type": "object",
                "properties": {
                    "weights": {
                        "type": "object",
                        "description": "Domain -> weight percentage mapping. Must sum to 100.",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Brief reason for this weight distribution.",
                    },
                },
                "required": ["weights", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "log_task",
            "description": (
                "Persist a task to today's daily log. MUST be called TWICE per task: "
                "(1) immediately when you present/assign the task with status='assigned', "
                "(2) again when the user reports the outcome with status in "
                "{completed, partial, skipped} and the SAME task_id. "
                "If you don't provide task_id, one will be generated and returned — "
                "remember it so you can update the same row on completion."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Stable ID for this task. Reuse to update an existing row. Optional on first call.",
                    },
                    "type": {
                        "type": "string",
                        "enum": ["read", "solve", "build", "review", "reflect"],
                    },
                    "domain": {
                        "type": "string",
                        "description": "Skill domain, e.g. coding_interviews, systems_design, llm_internals.",
                    },
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "difficulty": {"type": "integer", "minimum": 1, "maximum": 5},
                    "status": {
                        "type": "string",
                        "enum": ["assigned", "completed", "skipped", "partial"],
                        "description": "Default 'assigned' if omitted.",
                    },
                    "self_reported_difficulty": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                    },
                    "self_reported_confidence": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                    },
                    "time_spent_minutes": {"type": "integer"},
                },
                "required": ["type", "domain", "title", "difficulty"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_subgoal",
            "description": "Add a new subgoal/milestone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "category": {
                        "type": "string",
                        "enum": ["learning", "career_action", "personal_logistics", "project"],
                    },
                    "related_domains": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "deadline_day": {
                        "type": "integer",
                        "description": "Day number relative to start (e.g., 30 means Day 30).",
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["must_hit", "important", "nice_to_have"],
                    },
                },
                "required": ["title", "category", "deadline_day", "priority"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_subgoal",
            "description": "Update a subgoal's status or details.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subgoal_id": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["upcoming", "in_progress", "completed", "missed", "deferred"],
                    },
                    "new_deadline_day": {"type": "integer"},
                },
                "required": ["subgoal_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recommended_difficulty",
            "description": "Get the recommended difficulty level (1-5) for the next task in a given domain. Use this before assigning a new task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "description": "The skill domain to get difficulty for.",
                    },
                },
                "required": ["domain"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Read a file from the user's filesystem. Use this when the user mentions "
                "a file path they want you to review (e.g. a system design answer, code solution, "
                "or notes). Supports text files up to 100KB."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Absolute or relative path to the file to read.",
                    },
                },
                "required": ["path"],
            },
        },
    },
]


# --- Tool Handlers ---


def handle_tool_call(name: str, arguments: dict[str, Any]) -> str:
    handlers = {
        "save_profile": _handle_save_profile,
        "save_weightage": _handle_save_weightage,
        "log_task": _handle_log_task,
        "add_subgoal": _handle_add_subgoal,
        "update_subgoal": _handle_update_subgoal,
        "get_recommended_difficulty": _handle_get_recommended_difficulty,
        "read_file": _handle_read_file,
    }

    handler = handlers.get(name)
    if handler is None:
        msg = (
            f"Unknown tool '{name}'. Valid tools: {sorted(handlers.keys())}. "
            "Re-issue the call using one of these exact names."
        )
        return json.dumps({"error": msg, "available_tools": sorted(handlers.keys())})

    try:
        result = handler(arguments)
        return json.dumps(result, default=str)
    except Exception as e:
        return json.dumps(
            {
                "error": f"{type(e).__name__}: {e}",
                "tool": name,
                "arguments_received": arguments,
                "hint": "Check required fields and value types, then retry the call.",
            }
        )


def _handle_save_profile(args: dict) -> dict:
    profile = storage.load_profile() or UserProfile()

    if "name" in args:
        profile.name = args["name"]

    if any(k.startswith("goal_") for k in args):
        if profile.current_goal is None:
            profile.current_goal = Goal()
        if "goal_company" in args:
            profile.current_goal.company = args["goal_company"]
        if "goal_role" in args:
            profile.current_goal.role = args["goal_role"]
        if "goal_timeline_days" in args:
            profile.current_goal.timeline_days = args["goal_timeline_days"]
            profile.current_goal.start_date = date.today()
            profile.current_goal.target_date = date.today() + timedelta(
                days=args["goal_timeline_days"]
            )

    if "experience_years" in args:
        profile.experience.years = args["experience_years"]
    if "experience_languages" in args:
        profile.experience.languages = args["experience_languages"]
    if "experience_domains" in args:
        profile.experience.domains = args["experience_domains"]
    if "education" in args:
        profile.experience.education = args["education"]

    if "weekday_hours" in args:
        profile.availability.weekday_hours = args["weekday_hours"]
    if "weekend_hours" in args:
        profile.availability.weekend_hours = args["weekend_hours"]

    if "learning_style" in args:
        from .models import LearningStyle
        profile.preferences.learning_style = LearningStyle(args["learning_style"])
    if "difficulty_tolerance" in args:
        profile.preferences.difficulty_tolerance = args["difficulty_tolerance"]

    if "proficiency" in args:
        profile.proficiency.update(args["proficiency"])

    if "onboarding_complete" in args:
        profile.onboarding_complete = args["onboarding_complete"]

    storage.save_profile(profile)

    result: dict[str, Any] = {"status": "saved", "onboarding_complete": profile.onboarding_complete}

    if args.get("onboarding_complete") and profile.onboarding_complete:
        weights = calculate_initial_weightage(profile)
        weightage = storage.load_weightage()
        weightage.current_weights = weights
        weightage.history.append(
            WeightageEntry(date=date.today(), weights=weights, reason="Initial weights from onboarding profile")
        )
        storage.save_weightage(weightage)
        result["initial_weights"] = weights

    return result


def _handle_save_weightage(args: dict) -> dict:
    weights = args["weights"]
    reason = args.get("reason", "Updated weights")

    total = sum(weights.values())
    if abs(total - 100) > 1:
        return {"error": f"Weights must sum to 100, got {total}"}

    weightage = storage.load_weightage()
    weightage.current_weights = weights
    weightage.history.append(
        WeightageEntry(date=date.today(), weights=weights, reason=reason)
    )

    storage.save_weightage(weightage)
    return {"status": "saved", "weights": weights}


def _parse_task_type(raw: str | None, existing: TaskEntry | None) -> TaskType:
    """Best-effort parse of the LLM's type value into a valid TaskType."""
    candidate = (raw or (existing.type.value if existing else "review")).lower().strip()
    try:
        return TaskType(candidate)
    except ValueError:
        return existing.type if existing else TaskType.REVIEW


def _handle_log_task(args: dict) -> dict:
    today_log = storage.ensure_today_log()

    task_id = args.get("task_id") or f"task_{uuid.uuid4().hex[:8]}"
    status = args.get("status", "assigned")

    existing_idx = next(
        (i for i, t in enumerate(today_log.tasks) if t.id == task_id), None
    )
    existing = today_log.tasks[existing_idx] if existing_idx is not None else None

    task_entry = TaskEntry(
        id=task_id,
        type=_parse_task_type(args.get("type"), existing),
        domain=args.get("domain") or (existing.domain if existing else "general"),
        title=args.get("title") or (existing.title if existing else task_id),
        description=args.get("description") or (existing.description if existing else ""),
        difficulty=args.get("difficulty") or (existing.difficulty if existing else 3),
        status=TaskStatus(status),
        self_reported_difficulty=args.get("self_reported_difficulty"),
        self_reported_confidence=args.get("self_reported_confidence"),
        time_spent_minutes=args.get("time_spent_minutes"),
    )

    if existing_idx is not None:
        today_log.tasks[existing_idx] = task_entry
    else:
        today_log.tasks.append(task_entry)

    storage.save_daily_log(today_log)

    result: dict[str, Any] = {
        "status": "logged",
        "task_id": task_entry.id,
        "task_status": task_entry.status.value,
    }

    is_terminal = task_entry.status in (TaskStatus.COMPLETED, TaskStatus.SKIPPED, TaskStatus.PARTIAL)
    profile = storage.load_profile()
    if is_terminal and profile:
        current_score = profile.proficiency.get(task_entry.domain)
        new_score = calculate_proficiency_update(
            domain=task_entry.domain,
            current_score=current_score,
            task_difficulty=task_entry.difficulty,
            task_completed=(task_entry.status == TaskStatus.COMPLETED),
            self_reported_difficulty=task_entry.self_reported_difficulty,
            self_reported_confidence=task_entry.self_reported_confidence,
        )
        profile.proficiency[task_entry.domain] = new_score
        storage.save_profile(profile)
        result["updated_proficiency"] = {task_entry.domain: new_score}

        recent_results = _get_recent_results(task_entry.domain)
        next_difficulty = calculate_adaptive_difficulty(
            domain=task_entry.domain,
            current_proficiency=new_score,
            recent_results=recent_results,
        )
        result["recommended_next_difficulty"] = next_difficulty

    return result


def _get_recent_results(domain: str, limit: int = 5) -> list[dict]:
    """Pull the last N terminal task results for a domain from progress history."""
    progress = storage.load_progress()
    results: list[dict] = []
    for log in sorted(progress.daily_logs, key=lambda l: l.date, reverse=True):
        for task in log.tasks:
            if task.domain != domain:
                continue
            if task.status == TaskStatus.ASSIGNED:
                continue
            results.append({
                "difficulty": task.difficulty,
                "completed": task.status == TaskStatus.COMPLETED,
                "self_reported_difficulty": task.self_reported_difficulty,
            })
            if len(results) >= limit:
                return results
    return results


def _handle_add_subgoal(args: dict) -> dict:
    profile = storage.load_profile()
    start_date = date.today()
    if profile and profile.current_goal:
        start_date = profile.current_goal.start_date

    deadline_day = args["deadline_day"]
    deadline_date = start_date + timedelta(days=deadline_day - 1)

    subgoal = Subgoal(
        id=f"sg_{uuid.uuid4().hex[:8]}",
        title=args["title"],
        category=SubgoalCategory(args["category"]),
        related_domains=args.get("related_domains", []),
        deadline_day=deadline_day,
        deadline_date=deadline_date,
        priority=SubgoalPriority(args["priority"]),
    )

    storage.add_subgoal(subgoal)
    return {"status": "added", "subgoal_id": subgoal.id, "title": subgoal.title}


def _handle_update_subgoal(args: dict) -> dict:
    updates: dict[str, Any] = {}

    if "status" in args:
        updates["status"] = SubgoalStatus(args["status"])
        if args["status"] == "completed":
            updates["completed_at"] = datetime.now()

    if "new_deadline_day" in args:
        profile = storage.load_profile()
        start_date = date.today()
        if profile and profile.current_goal:
            start_date = profile.current_goal.start_date
        updates["deadline_day"] = args["new_deadline_day"]
        updates["deadline_date"] = start_date + timedelta(days=args["new_deadline_day"] - 1)
        updates["deferred_count"] = (
            storage.load_subgoals()
            and next(
                (sg.deferred_count for sg in storage.load_subgoals() if sg.id == args["subgoal_id"]),
                0,
            )
            or 0
        ) + 1

    result = storage.update_subgoal(args["subgoal_id"], updates)
    if result is None:
        return {"error": f"Subgoal {args['subgoal_id']} not found"}

    return {"status": "updated", "subgoal_id": result.id, "new_status": result.status.value}


def _handle_get_recommended_difficulty(args: dict) -> dict:
    domain = args["domain"]
    profile = storage.load_profile()

    if profile is None:
        return {"error": "No profile found. Complete onboarding first."}

    current_proficiency = profile.proficiency.get(domain)
    if current_proficiency is None:
        return {"recommended_difficulty": 3, "domain": domain, "note": "No proficiency data yet, defaulting to medium"}

    recent_results = _get_recent_results(domain)
    difficulty = calculate_adaptive_difficulty(
        domain=domain,
        current_proficiency=current_proficiency,
        recent_results=recent_results,
    )

    return {
        "recommended_difficulty": difficulty,
        "domain": domain,
        "current_proficiency": current_proficiency,
        "recent_tasks_considered": len(recent_results),
    }


def _handle_read_file(args: dict) -> dict:
    path_str = args.get("path", "")
    if not path_str:
        return {"error": "No path provided."}

    content, error = read_file(path_str)
    if error is not None:
        return {"error": error}

    from pathlib import Path
    resolved = Path(path_str).expanduser().resolve()
    return {
        "status": "read",
        "path": str(resolved),
        "size_bytes": len(content.encode()),
        "content": content,
    }
