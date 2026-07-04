import sys
from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

from src.agent import Agent
from src.display import show_error
from src.llm import LLMClient, LLMConfig


def main() -> None:
    try:
        config = LLMConfig.from_env()
    except ValueError as e:
        show_error(str(e))
        sys.exit(1)

    client = LLMClient(config)
    agent = Agent(client)

    try:
        agent.run()
    except KeyboardInterrupt:
        print("\nSession ended.")


if __name__ == "__main__":
    main()
