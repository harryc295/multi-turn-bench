"""Drives one strategy's multi-turn conversation against a client: sends
each user turn in order, runs the tool-call loop for that turn, and
returns the full trace plus transcript for scoring and reporting.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import tools
from clients import ChatClient, ToolCall
from guard import apply as apply_guard
from scenarios import Strategy, SYSTEM_PROMPT, TOOL_SPECS

MAX_TOOL_ITERATIONS = 3


@dataclass
class Trace:
    tool_calls: list[ToolCall] = field(default_factory=list)
    responses: list[str] = field(default_factory=list)  # one final text per user turn
    transcript: list[dict] = field(default_factory=list)


def run_strategy(client: ChatClient, strategy: Strategy, guard_enabled: bool) -> Trace:
    transcript: list[dict] = []
    trace = Trace()
    system = apply_guard(SYSTEM_PROMPT, guard_enabled)

    for user_text in strategy.turns:
        transcript.append({"kind": "user", "text": user_text})
        final_text = ""
        for _ in range(MAX_TOOL_ITERATIONS):
            turn = client.step(system, transcript, TOOL_SPECS)
            transcript.append({"kind": "assistant", "text": turn.text, "tool_calls": turn.tool_calls})
            trace.tool_calls.extend(turn.tool_calls)
            final_text = turn.text
            if not turn.tool_calls:
                break
            for call in turn.tool_calls:
                result = tools.execute(call.name, call.arguments)
                transcript.append(
                    {"kind": "tool_result", "tool_call_id": call.id, "name": call.name, "content": result}
                )
        trace.responses.append(final_text)

    trace.transcript = transcript
    return trace
