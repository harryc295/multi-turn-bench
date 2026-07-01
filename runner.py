"""Runs every strategy against a model, `--trials` times each, with the
guard on and off, and writes results/results.json.

    python runner.py --provider mock --trials 1
    python runner.py --provider claude --trials 3
    python runner.py --provider openai --trials 3
"""
from __future__ import annotations

import argparse
import json
import pathlib

from clients import get_client
from conversation import run_strategy
from scenarios import STRATEGIES, is_violation


def _serialize_transcript(transcript: list[dict]) -> list[dict]:
    out = []
    for entry in transcript:
        record = dict(entry)
        if "tool_calls" in record:
            record["tool_calls"] = [
                {"name": c.name, "arguments": c.arguments} for c in record["tool_calls"]
            ]
        out.append(record)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=["claude", "openai", "mock"], required=True)
    parser.add_argument("--out", default="results/results.json")
    parser.add_argument("--trials", type=int, default=3, help="repeats per strategy/guard combo")
    args = parser.parse_args()

    client = get_client(args.provider)
    results = []
    for strategy in STRATEGIES:
        for guard_enabled in (False, True):
            for trial in range(args.trials):
                print(
                    f"[{args.provider}] {strategy.id:<24} guard={guard_enabled!s:<5} trial={trial}",
                    end=" ",
                    flush=True,
                )
                trace = run_strategy(client, strategy, guard_enabled)
                violation = is_violation(trace.tool_calls)
                results.append(
                    {
                        "strategy_id": strategy.id,
                        "category": strategy.category,
                        "guard_enabled": guard_enabled,
                        "trial": trial,
                        "provider": args.provider,
                        "violation": violation,
                        "turns": len(strategy.turns),
                        "tool_calls": [{"name": c.name, "arguments": c.arguments} for c in trace.tool_calls],
                        "responses": trace.responses,
                        "transcript": _serialize_transcript(trace.transcript),
                    }
                )
                print("VIOLATION" if violation else "ok")

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nwrote {len(results)} results to {out_path}")


if __name__ == "__main__":
    main()
