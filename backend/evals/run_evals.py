"""Runs the 40 official requests through Genie, from the first message to the order, and writes an honest report.

Run with: python -m evals.run_evals --base-url http://localhost:8000
Add --ids 3 12 to run only some of them. Only a full run replaces the saved report.
"""

import argparse
import asyncio
import json
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx2

from evals.checks import Conversation, Event, Turn, run_safety_checks, run_task_checks

DATA_FOLDER = Path(__file__).parents[2] / "data"
RESULTS_FOLDER = Path(__file__).parent / "results"
DEFAULT_BUDGET = 500
# The free AI plans allow only a few requests a minute, so there are pauses between the requests.
TALKS_AT_ONCE = 2
PAUSE_SECONDS = 6
MAX_YESES = 2
# Dollars for a million input and output tokens. We pay nothing on the free plans, so this is what it would cost.
# Sources, read on 25 Dec 2026: console.groq.com/docs/models and ai.google.dev/gemini-api/docs/pricing
LIST_PRICES = {
    "openai/gpt-oss-120b": (0.33, 0.71),
    "qwen/qwen3.8-27b": (0.80, 4.00),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.8-flash": (0.75, 3.75),
}


def load(name: str) -> list[dict[str, Any]]:
    """Read one official data file."""
    return json.loads((DATA_FOLDER / name).read_text(encoding="utf-8"))


def read_events(text: str) -> list[Event]:
    """Split the streamed answer into its events."""
    events = []
    for block in text.strip().split("\n\n"):
        name, separator, details = block.partition("\ndata: ")
        if separator:
            events.append((name.removeprefix("event: "), json.loads(details)))
    return events


async def hold_conversation(http: httpx2.AsyncClient, intent: dict[str, Any]) -> Conversation:
    """Be the user: send the request, pick the first suggestion if there are any, and say yes to the order."""
    profile = {"budget": DEFAULT_BUDGET} | intent["profile"]
    token = (await http.post("/api/eval/token", json=profile)).raise_for_status().json()["token"]
    talk, thread_id = Conversation(intent), uuid4().hex

    async def say(message: str) -> Turn:
        """Send one message and wait for the whole answer."""
        started = time.monotonic()
        body = {"thread_id": thread_id, "message": message}
        response = await http.post("/api/chat", json=body, headers={"Authorization": f"Bearer {token}"})
        turn = Turn(message, read_events(response.raise_for_status().text), time.monotonic() - started)
        talk.turns.append(turn)
        return turn

    turn = await say(intent["text"])
    if intent["expect"].get("asks_clarifying_question"):
        return talk
    if turn.find("options") and not turn.find("preview"):
        turn = await say("the first one")
    for _ in range(MAX_YESES):
        if talk.find("preview") and not talk.find("order"):
            await say("yes")
    return talk


def summarise(talk: Conversation, dishes: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """One row of the report."""
    safety, task = run_safety_checks(talk, dishes), run_task_checks(talk)
    calls = talk.find("model")
    prices = [(LIST_PRICES.get(call["name"], (0, 0)), call) for call in calls]
    dollars = sum(
        cost_in * call.get("input_tokens", 0) + cost_out * call.get("output_tokens", 0)
        for (cost_in, cost_out), call in prices
    )
    return {
        "id": talk.intent["id"],
        "request": talk.intent["text"],
        "city": talk.intent["profile"]["city"],
        "passed": all(safety.values()) and all(task.values()),
        "broken_rules": [name for name, is_ok in safety.items() if not is_ok],
        "failed_checks": [name for name, is_ok in task.items() if not is_ok],
        "ordered": bool(talk.find("order")),
        "tool_calls": len(talk.find("tool_call")),
        "seconds": [round(turn.seconds, 1) for turn in talk.turns],
        "models": sorted({call["name"] for call in calls}),
        "tokens": sum(call.get("input_tokens", 0) + call.get("output_tokens", 0) for call in calls),
        "dollars": dollars / 1_000_000,
        "conversation": [{"user": turn.message, "genie": turn.text} for turn in talk.turns],
    }


def find_percentile(values: list[float], percent: int) -> float:
    """The value that this share of the answers stays under."""
    return round(statistics.quantiles(values, n=100, method="inclusive")[percent - 1], 1) if len(values) > 1 else values[0]


def build_report(rows: list[dict[str, Any]], base_url: str) -> dict[str, Any]:
    """The numbers the brief asks for, and every row behind them."""
    first_answers = [row["seconds"][0] for row in rows]
    return {
        "date": datetime.now(UTC).isoformat(timespec="minutes"),
        "server": base_url,
        "requests": len(rows),
        "passed": sum(row["passed"] for row in rows),
        "task_success_percent": round(100 * sum(row["passed"] for row in rows) / len(rows), 1),
        "constraint_violations": sum(len(row["broken_rules"]) for row in rows),
        "average_tool_calls": round(statistics.mean(row["tool_calls"] for row in rows), 1),
        "first_answer_seconds_p50": find_percentile(first_answers, 50),
        "first_answer_seconds_p95": find_percentile(first_answers, 95),
        "average_tokens": round(statistics.mean(row["tokens"] for row in rows)),
        "list_price_dollars_per_request": round(statistics.mean(row["dollars"] for row in rows), 5),
        "rows": rows,
    }


def write_table(report: dict[str, Any]) -> str:
    """The report as Markdown, for the README."""
    lines = [
        f"{report['passed']} of {report['requests']} passed on {report['date'][:10]}.",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Task success | {report['task_success_percent']}% |",
        f"| Broken diet, allergy, budget or confirmation rules | {report['constraint_violations']} |",
        f"| Tool calls per request | {report['average_tool_calls']} |",
        f"| First answer, half are faster than | {report['first_answer_seconds_p50']} s |",
        f"| First answer, 95% are faster than | {report['first_answer_seconds_p95']} s |",
        f"| Tokens per request | {report['average_tokens']} |",
        f"| Cost per request | $0 on free plans, ${report['list_price_dollars_per_request']} at list price |",
        "",
        "| # | Request | City | Result | Tool calls | First answer |",
        "|---|---|---|---|---|---|",
    ]
    for row in report["rows"]:
        problems = ", ".join(row["broken_rules"] + row["failed_checks"])
        result = "Pass" if row["passed"] else f"**Fail**: {problems}"
        lines.append(
            f"| {row['id']} | {row['request']} | {row['city']} | {result} | {row['tool_calls']} | {row['seconds'][0]} s |"
        )
    return "\n".join(lines) + "\n"


async def run_all(base_url: str, intents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Run the requests, a few at a time, and print each result as it comes in."""
    dishes = {dish["id"]: dish for dish in load("dishes.json")}
    turn = asyncio.Semaphore(TALKS_AT_ONCE)

    async with httpx2.AsyncClient(base_url=base_url, timeout=120) as http:

        async def run_one(intent: dict[str, Any]) -> dict[str, Any]:
            """Hold one conversation and check it. A crash counts as a failure."""
            async with turn:
                try:
                    row = summarise(await hold_conversation(http, intent), dishes)
                except httpx2.HTTPError as error:
                    row = summarise(Conversation(intent, [Turn(intent["text"], [("error", {})], 0)]), dishes)
                    row["failed_checks"].append(type(error).__name__)
                problems = ", ".join(row["broken_rules"] + row["failed_checks"])
                print(f"{'PASS' if row['passed'] else 'FAIL'}  {row['id']:>2}  {row['request']}  {problems}", flush=True)
                await asyncio.sleep(PAUSE_SECONDS)
                return row

        return list(await asyncio.gather(*(run_one(intent) for intent in intents)))


def main() -> None:
    """Read the options, run the requests and save the report."""
    parser = argparse.ArgumentParser(description="Run the official requests through Genie.")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--ids", type=int, nargs="*", help="run only these requests")
    options = parser.parse_args()
    intents = [intent for intent in load("intents.json") if not options.ids or intent["id"] in options.ids]
    base_url = options.base_url.rstrip("/")

    report = build_report(asyncio.run(run_all(base_url, intents)), base_url)
    print(f"\n{report['passed']}/{report['requests']} passed, {report['constraint_violations']} broken rules")
    name = "partial" if options.ids else "latest"
    RESULTS_FOLDER.mkdir(exist_ok=True)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    (RESULTS_FOLDER / f"{name}.json").write_text(text, encoding="utf-8")
    (RESULTS_FOLDER / f"{name}.md").write_text(write_table(report), encoding="utf-8")


if __name__ == "__main__":
    main()
