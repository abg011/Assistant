# AI Upskilling Assistant

A strict, adaptive CLI coach that guides you through a structured interview prep plan. It tracks your progress, adjusts task difficulty based on performance, and holds you accountable daily.

## Quick Start

### 1. Install dependencies

```bash
uv sync
```

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/getting-started/installation/).

### 2. Set up your LLM provider

Copy the example env file and configure:

```bash
cp .env.example .env
```

Edit `.env` with your provider details. The app uses the OpenAI SDK format, so any compatible API works:

| Provider | Base URL | Model Example |
|----------|----------|---------------|
| Ollama (local, free) | `http://localhost:11434/v1` | `gemma4:26b` |
| Groq (free tier) | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o` |
| OpenRouter | `https://openrouter.ai/api/v1` | `anthropic/claude-sonnet-4-20250514` |

**For Ollama (Gemma 4):**

```bash
# Install and pull the model
ollama pull gemma4:26b

# .env config
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=gemma4:26b
```

### 3. Run it

```bash
uv run python main.py
```

## How It Works

### First Run — Onboarding

The assistant will ask you ~12 structured questions (multiple choice / numeric) to build your profile:

- Target company & role
- Timeline (days)
- Experience level
- Self-assessed proficiency per domain (1-5)
- Availability & learning preferences

After onboarding, it generates a topic weight distribution and you're ready for daily sessions.

### Daily Sessions

Each session follows this flow:

1. **Status check** — Day X, streak, phase
2. **Yesterday review** — Did you complete the task? (Yes/No/Partial)
3. **Today's task** — 1 primary + 1 optional, calibrated to your level
4. **Logging** — Results are saved, proficiency updates, next difficulty adjusts

### Domains Tracked

- Python
- Systems Design
- ML Fundamentals
- LLM Internals
- Coding Interviews
- Behavioral
- Open Source
- Technical Writing

### Adaptive Difficulty

After each task, the system updates your proficiency and recommends the next difficulty level (1-5). It keeps you in the stretch zone — challenged but not overwhelmed.

### Accountability

- Missed days get acknowledged directly
- Streaks are tracked and rewarded
- Subgoals can be added with deadlines
- Weekly check-ins for course correction

## Project Structure

```
├── main.py              # Entry point
├── .env.example         # LLM provider config template
├── pyproject.toml       # Project config & dependencies (uv)
├── uv.lock              # Lockfile
├── data/                # Persisted state (auto-created)
│   ├── profile.json     # User profile
│   ├── weightage.json   # Topic weight distribution
│   ├── progress.json    # Daily logs & streaks
│   └── subgoals.json    # Milestones
└── src/
    ├── agent.py         # Conversation loop & tool dispatch
    ├── llm.py           # Provider-agnostic LLM client
    ├── prompts.py       # System prompt builder
    ├── tools.py         # Tool definitions & handlers
    ├── scoring.py       # Proficiency & difficulty algorithms
    ├── models.py        # Pydantic data models
    ├── storage.py       # JSON file persistence
    └── display.py       # Terminal UI (Rich)
```

## Commands

While in a session, just type naturally. Special commands:

- `quit` / `exit` / `q` — End the session
- `Ctrl+C` — Force exit

## Data

All state is stored in `data/` as JSON files. You can inspect or reset them:

```bash
# Reset everything (start fresh)
rm -rf data/

# Peek at your profile
cat data/profile.json | python -m json.tool
```

## Notes

- **Weights are constant for now.** The rebalancing algorithm (`should_rebalance_weights`) is stubbed — this is a future RL problem. Initial weights are set at onboarding and stay fixed.
- **No web access.** The LLM cannot browse the internet. Resource links come from training data.
- **Tool calling required.** Use a model that supports function calling (Gemma 4, GPT-4o, Llama 3.3 70B, etc.). Small models (<7B) may struggle with the system prompt complexity.
