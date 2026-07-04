"""Scoring and adaptation algorithms.

These are the core "brain" functions — the business logic that determines
how the assistant adapts to the user. Stubbed for manual implementation.

NOTE: Weight rebalancing (should_rebalance_weights) is intentionally a no-op
for now. This is fundamentally a reinforcement learning problem — the system
needs to learn optimal weight trajectories from user performance signals.
Keeping weights constant until that's built properly.
"""

from __future__ import annotations

from .models import DEFAULT_DOMAINS, ProgressData, TopicWeightage, UserProfile


# === IMPLEMENT THIS ===
def calculate_initial_weightage(profile: UserProfile) -> dict[str, float]:
    """Determine initial topic weight distribution based on the user's profile.

    Purpose:
        After onboarding, this function decides how to split the user's time
        across skill domains. Domains where the user is weakest relative to
        the target should get higher weight.

    Inputs:
        profile: Completed user profile with proficiency scores (1-5 per domain),
                 goal info (company, role, timeline), and experience.

    Outputs:
        dict mapping domain name -> weight as a percentage (values must sum to 100).
        Example: {"coding_interviews": 25, "ml_fundamentals": 20, ...}

    Constraints:
        - All domains in DEFAULT_DOMAINS must be present in output.
        - Weights must sum to 100.
        - No domain should be 0 — even strong areas need maintenance.
        - Factor in: proficiency gaps, role requirements, timeline pressure.

    TODO: implement — currently returns equal distribution.
    """
    # n = len(DEFAULT_DOMAINS)
    # return {domain: round(100 / n, 1) for domain in DEFAULT_DOMAINS}
    return {
        "python": 8,
        "systems_design": 25,
        "ml_fundamentals": 15,
        "llm_internals": 15,
        "coding_interviews": 25,
        "behavioral": 5,
        "open_source": 4,
        "technical_writing": 3,
    }


# === IMPLEMENT THIS ===
def calculate_proficiency_update(
    domain: str,
    current_score: int | None,
    task_difficulty: int,
    task_completed: bool,
    self_reported_difficulty: int | None,
    self_reported_confidence: int | None,
) -> int:
    """Update a domain's proficiency score after a task attempt.

    Purpose:
        After the user completes (or fails) a task, recalculate their
        proficiency in the relevant domain.

    Inputs:
        domain: The skill domain (e.g., "python", "ml_fundamentals").
        current_score: Current proficiency score (1-5), or None if first task.
        task_difficulty: Difficulty of the attempted task (1-5).
        task_completed: Whether the user completed the task.
        self_reported_difficulty: User's perception of difficulty (1-5).
        self_reported_confidence: User's confidence in their understanding (1-5).

    Outputs:
        Updated proficiency score (1-5).

    Constraints:
        - Score must stay in [1, 5] range.
        - Completing a hard task should boost score more than an easy one.
        - Failing an easy task should signal a potential score decrease.
        - Self-reported confidence is a secondary signal (users can be miscalibrated).

    TODO: implement — currently returns current score or 3 as default.
    """
    if current_score is None:
        return 3
    return current_score


# === IMPLEMENT THIS ===
def calculate_adaptive_difficulty(
    domain: str,
    current_proficiency: int,
    recent_results: list[dict],
) -> int:
    """Determine the appropriate difficulty for the next task in a domain.

    Purpose:
        Keep the user in the "stretch zone" — challenged but not overwhelmed.

    Inputs:
        domain: The skill domain.
        current_proficiency: User's current proficiency score (1-5).
        recent_results: Last 5 task results in this domain, each a dict with:
            - "difficulty": int (1-5)
            - "completed": bool
            - "self_reported_difficulty": int | None (1-5)

    Outputs:
        Recommended difficulty for the next task (1-5).

    Constraints:
        - If the last 3 tasks were completed easily, bump up.
        - If the last 2 tasks were failed/struggled, bump down.
        - Never jump more than 1 level at a time.
        - Default to current_proficiency level if no history.

    TODO: implement — currently returns current proficiency.
    """
    return current_proficiency


# === IMPLEMENT THIS ===
def should_rebalance_weights(
    profile: UserProfile,
    progress: ProgressData,
    weightage: TopicWeightage,
) -> dict[str, float] | None:
    """Determine if topic weights should be rebalanced, and propose new weights.

    Purpose:
        Weekly (or when significant progress occurs), check whether the
        current weight distribution still makes sense and propose adjustments.

    Inputs:
        profile: Current user profile with proficiency scores.
        progress: Full progress history.
        weightage: Current weightage state including history.

    Outputs:
        New weight dict if rebalancing is recommended, None if current weights are fine.
        If returning weights, they must sum to 100 and cover all domains.

    Constraints:
        - Don't rebalance more than once per week.
        - Domains that hit target proficiency should lose weight.
        - Weak areas (score < 3 or repeated failures) should gain weight.
        - Near-deadline: shift weight toward interview-critical domains.
        - Keep changes incremental (max 5% shift per domain per rebalance).

    TODO: implement — currently returns None (no rebalancing).
    """
    return None
