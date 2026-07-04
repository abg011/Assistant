from __future__ import annotations

import json
from typing import Any

from . import display, storage
from .file_input import resolve_file_references
from .llm import LLMClient, LLMResponse
from .prompts import build_system_prompt
from .tools import TOOLS, handle_tool_call


class Agent:
    def __init__(self, client: LLMClient):
        self._client = client
        self._messages: list[dict[str, Any]] = []

    def run(self) -> None:
        display.show_banner()
        display.show_provider_info(self._client.provider_info)

        profile = storage.load_profile()
        system_prompt = build_system_prompt(profile)

        self._messages = []

        if profile is None or not profile.onboarding_complete:
            self._messages.append(
                {"role": "user", "content": "I'm starting for the first time. Begin onboarding."}
            )
        else:
            storage.ensure_today_log()
            self._messages.append(
                {"role": "user", "content": "Start today's session."}
            )

        response = self._call_llm(system_prompt)
        self._display_response(response)

        while True:
            user_input = display.get_user_input()

            if user_input is None or user_input.lower() in ("quit", "exit", "q"):
                display.show_goodbye()
                break

            if not user_input:
                continue

            resolved, file_attachments = resolve_file_references(user_input)
            for att in file_attachments:
                display.show_file_attached(att.path, att.size_bytes)

            self._messages.append({"role": "user", "content": resolved})

            profile = storage.load_profile()
            system_prompt = build_system_prompt(profile)

            response = self._call_llm(system_prompt)
            self._display_response(response)

    def _call_llm(self, system_prompt: str) -> LLMResponse:
        response = self._client.chat(
            messages=self._messages,
            system=system_prompt,
            tools=TOOLS,
        )

        self._process_response(response, system_prompt)
        return response

    def _process_response(self, response: LLMResponse, system_prompt: str) -> None:
        if response.raw:
            self._messages.append(self._serialize_assistant_message(response))

        if not response.tool_calls:
            return

        for tc in response.tool_calls:
            display.show_tool_activity(tc.name)
            result = handle_tool_call(tc.name, tc.arguments)
            self._maybe_warn_on_tool_error(tc.name, result)

            self._messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                }
            )

        followup = self._client.chat(
            messages=self._messages,
            system=system_prompt,
            tools=TOOLS,
        )

        if followup.raw:
            self._messages.append(self._serialize_assistant_message(followup))

        if followup.tool_calls:
            self._process_response(followup, system_prompt)
        else:
            response.content = followup.content
            response.tool_calls = []

    def _serialize_assistant_message(self, response: LLMResponse) -> dict[str, Any]:
        msg: dict[str, Any] = {"role": "assistant"}

        if response.tool_calls:
            msg["content"] = response.content or ""
            msg["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.name,
                        "arguments": __import__("json").dumps(tc.arguments),
                    },
                }
                for tc in response.tool_calls
            ]
        else:
            msg["content"] = response.content or ""

        return msg

    def _display_response(self, response: LLMResponse) -> None:
        if response.content:
            display.show_agent_message(response.content)

    def _maybe_warn_on_tool_error(self, name: str, raw_result: str) -> None:
        try:
            parsed = json.loads(raw_result)
        except (TypeError, ValueError):
            return
        if isinstance(parsed, dict) and parsed.get("error"):
            display.show_error(
                f"Tool '{name}' did not succeed: {parsed.get('error')}"
            )
