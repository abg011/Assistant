# PRD: AI Upskilling Assistant

> **Version:** 0.2.0  
> **Author:** Abhinav Gupta  
> **Created:** 2026-05-07  
> **Last Updated:** 2026-05-07  
> **Status:** Draft

---

## 1. Vision

A personal AI agent that acts as a **firm, adaptive teacher** — planning, tracking, and pushing the user toward a specific career goal through daily tasks, curated resources, progress tracking, and honest feedback.

**Current Goal:** Land a Software Engineer role at Anthropic.

As goals evolve, the assistant evolves with them.

---

## 2. Problem Statement

Self-directed upskilling suffers from:

- **No structure** — random YouTube binges, scattered notes, no progression.
- **No accountability** — easy to skip days, no consequences, no one tracking.
- **No adaptivity** — generic courses don't adjust to strengths/weaknesses.
- **No feedback loop** — no one to tell you what's working and what's not.

This assistant eliminates all four by being a personalized, strict, data-driven coach.

---

## 3. Target User

**Primary:** Abhinav Gupta (solo user, personal project).

**Profile:**
- Working software engineer aiming for a top-tier AI company.
- Needs structured daily guidance, not generic advice.
- Responds well to accountability and streak-based motivation.
- Limited free time — every task must be high-leverage.

---

## 4. Core Principles

| Principle | Description |
|---|---|
| **Firm, not friendly** | The agent is a strict teacher. It rewards consistency and penalizes breaks. No sugarcoating. |
| **Objective interactions** | Questions are yes/no, multiple-choice, or rating-scale. Minimize free-text input from user. |
| **Incremental difficulty** | Tasks start at current level and ramp up based on demonstrated competence. |
| **Data-driven adaptation** | Every response, completion time, skip, and score feeds into the user model. |
| **Free-first resources** | Prioritize free, high-quality resources. Surface paid options only when they're significantly better. |

---

## 5. Features

### 5.1 Goal Onboarding & Profiling

**Purpose:** Understand the user's current state, target, and timeline.

**Behavior:**
- On first interaction, the agent runs a structured onboarding flow.
- Questions are objective: multiple-choice, yes/no, scale-based (1-5).
- Covers:
  - Target role & company (e.g., SWE at Anthropic).
  - Current experience level (years, domains, languages).
  - Familiarity with key topics (systems design, ML/AI, Python, distributed systems, etc.).
  - Available hours per day/week.
  - Target timeline (e.g., 6 months, 1 year).
  - Learning style preferences (reading vs. building vs. watching).
- Output: A **User Profile** that seeds the curriculum engine.

**Re-profiling:** The agent can re-run parts of onboarding if goals change (user says "I want to update my aim").

---

### 5.2 Curriculum Engine

**Purpose:** Generate a personalized, phased learning plan aligned to the goal.

**Behavior:**
- Breaks the goal into **skill domains** (e.g., for Anthropic SWE: Python, systems design, ML fundamentals, LLM internals, coding interviews, behavioral prep).
- For each domain, defines **proficiency levels** (Novice → Competent → Proficient → Expert).
- Maps the user's current proficiency (from onboarding) to target proficiency.
- Generates a **phased roadmap** with weekly themes and daily tasks.
- Uses internet search to find:
  - Free resources: blog posts, papers, open-source repos, YouTube lectures, LeetCode problems, free courses.
  - Paid options (flagged clearly): courses, books, platforms.
- Roadmap is adaptive — recalculated weekly based on progress data.

**Skill Domains (Anthropic SWE — Initial Set):**

| Domain | Why |
|---|---|
| Python (advanced) | Primary language at Anthropic |
| Systems Design | Large-scale distributed systems |
| ML/AI Fundamentals | Core to the company's mission |
| LLM Internals | Transformers, RLHF, alignment, inference |
| Coding Interviews | DSA, problem-solving under pressure |
| Behavioral / Culture Fit | Anthropic's values: safety, rigor, humility |
| Open Source / Side Projects | Demonstrable work, GitHub presence |
| Technical Writing | Clear communication, design docs |

#### 5.2.1 Topic Weightage System

**Purpose:** Not all domains matter equally. The agent suggests how to split time across topics and continuously rebalances as the user progresses.

**Initial Weightage:**
- During onboarding, the agent proposes an initial % allocation across all skill domains based on:
  - The target role's requirements (scraped from job postings + known expectations).
  - The user's current proficiency gaps (bigger gap = higher weight).
  - Time to deadline (closer deadline = heavier weight on interview-critical topics).
- Example initial split for Anthropic SWE with 100-day timeline:

| Domain | Weight | Rationale |
|---|---|---|
| Coding Interviews | 25% | Gate-opener — must pass to get in |
| ML/AI Fundamentals | 20% | Core to the mission |
| LLM Internals | 15% | Differentiator for Anthropic specifically |
| Python (advanced) | 15% | Daily tool — must be fluent |
| Systems Design | 10% | Senior-track signal |
| Behavioral / Culture Fit | 5% | Important but lower prep volume |
| Open Source / Side Projects | 5% | Background signal, not daily prep |
| Technical Writing | 5% | Background signal |

**Dynamic Rebalancing:**
- Weights are recalculated **weekly** based on:
  - Proficiency changes — if a domain hits target, its weight drops and redistributes.
  - Weak area detection — domains with low scores or repeated struggles get a weight bump.
  - Timeline pressure — as deadline approaches, weight shifts toward interview-critical topics.
  - Subgoal deadlines — if a subgoal requires specific domains, those get temporary weight boosts.
- The agent **proposes** new weights and asks the user to confirm (objective: "Accept suggested weights? Y/N" or "Adjust? Pick domain to increase/decrease").
- User can manually override weights at any time.

**Visibility:**
- Current weightage is shown in weekly reports.
- Daily tasks reflect the weightage — a domain with 25% weight gets ~25% of task time.
- Historical weight changes are tracked so the user can see how focus shifted over time.

---

### 5.3 Daily Task Engine

**Purpose:** Every day, the agent presents exactly what to do.

**Task Types:**
- **Read:** A paper, blog post, or chapter. Agent provides the link and a 2-3 sentence summary of what to look for.
- **Solve:** A coding problem (LeetCode, system design, ML implementation). Agent specifies the problem, expected difficulty, and time limit.
- **Build:** A mini-project or contribution (e.g., "implement a basic tokenizer", "contribute to an open-source LLM tool").
- **Review:** Revisit a previous weak area. Agent resurfaces past mistakes.
- **Reflect:** Short objective self-assessment (multiple-choice) on what was learned.

**Daily Flow:**
1. Agent greets with streak count and current phase.
2. Presents the day's task(s) — typically 1 primary + 1 optional.
3. User works on the task.
4. User reports completion (objective: done/not done, difficulty rating 1-5, confidence 1-5).
5. Agent logs the result and adjusts.

**Time Awareness:**
- Tasks are sized to fit the user's declared available hours.
- Weekday vs. weekend task sizing (configurable).

---

### 5.4 Progress Tracker

**Purpose:** Maintain a persistent, data-rich model of the user's journey.

**Tracked Metrics:**
- **Streak:** Consecutive days with at least one completed task.
- **Domain Proficiency:** Per-domain score, updated after each task.
- **Completion Rate:** % of assigned tasks completed.
- **Difficulty Curve:** Average difficulty of completed tasks over time.
- **Weak Areas:** Domains/topics with low scores or repeated struggles.
- **Strong Areas:** Domains where the user consistently excels.
- **Time Invested:** Total hours logged.
- **Consistency Score:** A composite metric factoring streak, completion rate, and regularity.

**Storage:** Local JSON/SQLite — no cloud dependency for personal data.

**Visualization:** Weekly summary with key metrics (text-based initially, charts later).

---

### 5.5 Adaptive Difficulty

**Purpose:** Ensure the user is always in the "stretch zone" — not bored, not overwhelmed.

**Behavior:**
- After each task, the agent evaluates:
  - Did the user complete it? How long did it take? Self-reported difficulty?
- If too easy (fast completion, low difficulty rating): bump up.
- If too hard (incomplete, high difficulty, low confidence): provide scaffolding, then retry at same level.
- Weak areas get **more frequent, slightly easier** tasks to build competence.
- Strong areas get **less frequent, harder** tasks to push toward mastery.

---

### 5.6 Accountability & Motivation System

**Purpose:** Be the strict teacher. Consistency is non-negotiable.

**Rewards:**
- Streak milestones (7 days, 30 days, 100 days) get recognition.
- Weekly "report card" with honest assessment.
- Unlocking harder challenges as a reward for sustained effort.

**Penalties:**
- Missed day: Agent acknowledges it directly. No guilt-tripping, but clear disappointment.
- Multiple misses: Agent recalculates plan, flags the risk to timeline.
- Extended break (3+ days): Agent requires a "re-entry" check-in before resuming — objective questions about commitment and revised availability.

**Feedback Loop:**
- Weekly: Agent asks for feedback (multiple-choice: "Was this week too hard / just right / too easy?", "Most useful task type?", "Anything blocking you?").
- Monthly: Deeper review of progress vs. plan. Roadmap adjustment.

---

### 5.7 Internet-Powered Resource Discovery

**Purpose:** Keep the curriculum fresh and aligned with real-world expectations.

**Behavior:**
- Agent searches the internet for:
  - Anthropic job postings (to track evolving requirements).
  - Recent Anthropic blog posts, papers, and open-source releases.
  - Interview experiences shared online.
  - High-quality free resources for each skill domain.
  - Community recommendations (Reddit, HN, Discord).
- Resources are categorized:
  - `FREE` — default priority.
  - `PAID_RECOMMENDED` — only when significantly better than free alternatives.
- Agent cites sources and provides direct links.

---

### 5.8 Interaction Design

**Purpose:** Keep interactions efficient and low-friction.

**Principles:**
- **Objective questions only:** Yes/No, multiple-choice (A/B/C/D), rating scales (1-5), number inputs.
- **No essays:** The user should never need to type more than a sentence.
- **Quick-response mode:** For daily check-ins, the user can respond with just a number or letter.
- **Conversation memory:** The agent remembers everything. No re-explaining.

**Example Interaction:**

```
AGENT: Day 23 | Streak: 12 | Phase: ML Fundamentals
       Subgoal "50 LeetCode by Day 45" — 18/50 done, 22 days left.
       Focus split: Coding 25% | ML 20% | LLM 15% | Python 15% | Other 25%

Today's task:
  PRIMARY: Read "Attention Is All You Need" (Sections 1-3). [Link]
  Focus on: Why self-attention replaces recurrence.
  Time estimate: 45 min.

  OPTIONAL: Solve LeetCode #146 (LRU Cache) — Medium.
  Time limit: 30 min.

How did yesterday's task go?
  A) Completed, felt easy
  B) Completed, felt about right
  C) Completed, but struggled
  D) Did not complete
```

---

### 5.9 Subgoals & Milestones

**Purpose:** The final goal is a mountain. Subgoals are the base camps. The user can define intermediate checkpoints with their own deadlines, and the agent plans around them.

**Concepts:**

- **Final Goal:** The north star (e.g., "Land SWE role at Anthropic in 100 days").
- **Subgoal:** A user-defined intermediate milestone with its own deadline and success criteria.
- Subgoals can be **learning-oriented** (e.g., "Complete ML fundamentals") or **action-oriented** (e.g., "Submit first application", "Put down notice period").

**Behavior:**

- User can add subgoals at any time via a simple command (e.g., "add subgoal").
- Agent asks objective questions to define each subgoal:
  - What's the subgoal? (short text — this is the one place a brief sentence is allowed)
  - Deadline? (date or "Day X")
  - Category? (A: Learning, B: Career Action, C: Personal/Logistics, D: Project)
  - Which domains does it relate to? (multi-select from active domains, or "None — it's an action item")
  - Priority? (A: Must-hit, B: Important, C: Nice-to-have)
- Agent validates subgoal feasibility against the timeline and current pace. If unrealistic, it flags the conflict and suggests alternatives.

**Example Subgoal Timeline (100-day plan):**

| Day | Subgoal | Category | Priority |
|---|---|---|---|
| Day 15 | Complete Python advanced topics assessment | Learning | Must-hit |
| Day 30 | Finish ML fundamentals, start applying to warm-up companies | Learning + Career Action | Must-hit |
| Day 30 | Put down notice period at current job | Personal/Logistics | Important |
| Day 45 | Complete 50 LeetCode problems (Medium+) | Learning | Must-hit |
| Day 60 | Have 1 meaningful open-source contribution | Project | Important |
| Day 70 | Do 2 mock system design interviews | Learning | Must-hit |
| Day 80 | Submit Anthropic application | Career Action | Must-hit |
| Day 90 | Complete all behavioral prep | Learning | Important |
| Day 100 | Interview-ready, final mock rounds done | Learning | Must-hit |

**Integration with Curriculum Engine:**
- Subgoals with related domains temporarily boost those domains' weightage as the subgoal deadline approaches.
- The daily task engine factors in upcoming subgoal deadlines — if "50 LeetCode problems by Day 45" is behind schedule, the agent increases DSA task frequency automatically.
- Action-oriented subgoals (non-learning) get **reminder tasks** — the agent surfaces them as to-dos on the relevant day.

**Tracking:**
- Each subgoal has a status: `upcoming` → `in_progress` → `completed` / `missed` / `deferred`.
- Subgoal progress is shown in the daily greeting and weekly reports.
- Missed subgoals trigger a checkpoint conversation — agent asks what happened (objective choices) and proposes a revised plan.
- Completed subgoals get acknowledged with the same firmness the agent brings to everything: brief recognition, then on to the next one.

**Subgoal Management:**
- User can list, edit, defer, or remove subgoals at any time.
- Agent can **suggest** subgoals based on the curriculum plan (e.g., "You're on track in ML. Consider adding a subgoal to start system design by Day 40.").
- Deferred subgoals require a new deadline — no indefinite deferrals.

---

## 6. Technical Architecture (High-Level)

```
┌──────────────────────────────────────────────┐
│                   User (CLI / Web)           │
└──────────────┬───────────────────────────────┘
               │
┌──────────────▼───────────────────────────────┐
│              Agent Core (LLM)                │
│  - Conversation management                   │
│  - Prompt engineering / system prompts       │
│  - Tool orchestration                        │
└──────┬──────────┬──────────┬─────────────────┘
       │          │          │
┌──────▼──┐ ┌────▼────┐ ┌───▼──────────┐
│ Curriculum│ │Progress │ │ Resource     │
│ Engine   │ │ Tracker │ │ Discovery    │
│          │ │         │ │ (Web Search) │
└──────┬───┘ └────┬────┘ └───┬──────────┘
       │          │          │
┌──────▼──────────▼──────────▼─────────────────┐
│              Data Layer                      │
│  - User Profile (JSON)                       │
│  - Progress History (SQLite)                 │
│  - Curriculum State (JSON)                   │
│  - Resource Cache (JSON)                     │
└──────────────────────────────────────────────┘
```

**Stack (Proposed):**

| Component | Tech |
|---|---|
| Agent Runtime | Python (LangGraph or raw LLM orchestration) |
| LLM Provider | Anthropic API (Claude) — dogfooding the target company's product |
| Data Storage | SQLite + JSON files (local-first) |
| Web Search | Tavily / SerpAPI / Brave Search API |
| Interface (v1) | CLI (rich terminal UI via `rich` or `textual`) |
| Interface (v2) | Web app (FastAPI + simple frontend) |
| Scheduling | Local cron or in-app daily trigger |

---

## 7. Data Model (Initial)

### User Profile
```json
{
  "name": "Abhinav Gupta",
  "current_goal": {
    "company": "Anthropic",
    "role": "Software Engineer",
    "timeline_days": 100,
    "start_date": "2026-05-07",
    "target_date": "2026-08-15"
  },
  "experience": {
    "years": null,
    "languages": [],
    "domains": [],
    "education": null
  },
  "availability": {
    "weekday_hours": null,
    "weekend_hours": null
  },
  "preferences": {
    "learning_style": null,
    "difficulty_tolerance": null
  },
  "proficiency": {
    "python": null,
    "systems_design": null,
    "ml_fundamentals": null,
    "llm_internals": null,
    "coding_interviews": null,
    "behavioral": null,
    "open_source": null,
    "technical_writing": null
  }
}
```

### Topic Weightage
```json
{
  "as_of_date": "2026-05-07",
  "version": 1,
  "weights": {
    "coding_interviews": 25,
    "ml_fundamentals": 20,
    "llm_internals": 15,
    "python": 15,
    "systems_design": 10,
    "behavioral": 5,
    "open_source": 5,
    "technical_writing": 5
  },
  "history": [
    {
      "date": "2026-05-07",
      "weights": { "...": "snapshot" },
      "reason": "Initial weightage from onboarding"
    }
  ]
}
```

### Subgoal
```json
{
  "id": "sg_001",
  "title": "Put down notice period",
  "category": "personal_logistics",
  "related_domains": [],
  "deadline_day": 30,
  "deadline_date": "2026-06-06",
  "priority": "important",
  "status": "upcoming",
  "created_at": "2026-05-07",
  "completed_at": null,
  "deferred_count": 0,
  "notes": null
}
```

### Daily Log Entry
```json
{
  "date": "2026-05-07",
  "day_number": 1,
  "streak": 1,
  "tasks": [
    {
      "id": "task_001",
      "type": "read",
      "domain": "llm_internals",
      "title": "Attention Is All You Need (Sections 1-3)",
      "difficulty": 3,
      "status": "completed",
      "self_reported_difficulty": 3,
      "self_reported_confidence": 4,
      "time_spent_minutes": 40
    }
  ],
  "feedback": null
}
```

---

## 8. Milestones

| Phase | Scope | Target |
|---|---|---|
| **v0.1 — Foundation** | Onboarding flow, user profile, basic daily task generation (hardcoded curriculum), streak tracking. CLI interface. | Week 1-2 |
| **v0.2 — Intelligence** | LLM-powered curriculum generation, adaptive difficulty, progress tracking with metrics. | Week 3-4 |
| **v0.3 — Internet-Aware** | Web search integration, dynamic resource discovery, Anthropic-specific content tracking. | Week 5-6 |
| **v0.4 — Accountability** | Rewards/penalties system, weekly reports, feedback loops, re-entry flows. | Week 7-8 |
| **v0.5 — Polish** | Better CLI UX, data visualization, export progress, shareable reports. | Week 9-10 |
| **v1.0 — Web Interface** | FastAPI backend, simple web frontend, notifications. | Week 11-14 |

---

## 9. Success Metrics

| Metric | Target |
|---|---|
| Daily engagement | 90%+ days active over any 30-day window |
| Task completion rate | 80%+ |
| Proficiency growth | Measurable improvement in all domains within 3 months |
| Interview readiness | Confident to apply within declared timeline |
| Streak record | 30+ day streak within first 2 months |

---

## 10. Open Questions

- [ ] Which LLM API tier? (Claude Sonnet for speed vs. Opus for depth?)
- [ ] Integrate spaced repetition for knowledge retention?
- [ ] Add mock interview mode (agent plays interviewer)?
- [ ] Social accountability — share progress with a friend/mentor?
- [ ] Mobile-friendly interface for on-the-go check-ins?

---

## 11. Evolution Path

This project is designed to grow:

1. **Goal expansion** — Switch from "Anthropic SWE" to any career goal. The curriculum engine stays the same, only the skill domains change.
2. **Multi-goal support** — Track multiple parallel goals (e.g., "get Anthropic job" + "build an open-source project").
3. **Community features** — If others want to use this, add multi-user support.
4. **Plugin system** — Add new task types, resource sources, or tracking mechanisms as plugins.

---

## Changelog

| Date | Version | Changes |
|---|---|---|
| 2026-05-07 | 0.2.0 | Added Topic Weightage System (5.2.1) and Subgoals & Milestones (5.9). Updated data model with weightage and subgoal schemas. Updated example interaction. |
| 2026-05-07 | 0.1.0 | Initial PRD created. |
