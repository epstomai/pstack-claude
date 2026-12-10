#!/usr/bin/env python3
"""Run one pstack panel seat on a non-Claude model through OpenCode.

Claude Code's Agent tool runs only Claude models, so a Gemini seat in an
arena, interrogate, or cross-judge panel runs here instead. Launch it with
the Bash tool and `run_in_background: true`, then read --out when it ends.

usage:
  opencode_seat.py --model google-ai-plan/gemini-4-neon#high \
      --dir <workdir> --brief <brief.md> --out <report.md> [--readonly]

--readonly runs OpenCode's `plan` agent, which cannot edit files.
Without it the seat runs the `build` agent with --auto, so it can edit its
own --dir (give it its own git worktree) and run commands.

Exit codes: 0 report written, 1 the seat failed (the reason is in --out),
2 bad arguments, 3 opencode is not installed.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_MODEL = "google-ai-plan/gemini-4-neon#high"
MAX_INLINE_BRIEF = 100_000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default=DEFAULT_MODEL, help="provider/model#variant, as `opencode models` lists it")
    parser.add_argument("--dir", required=True, type=Path, help="working directory the seat runs in")
    parser.add_argument("--brief", required=True, type=Path, help="file holding the full brief")
    parser.add_argument("--out", required=True, type=Path, help="report file to write")
    parser.add_argument("--readonly", action="store_true", help="run the read-only plan agent")
    parser.add_argument("--title", default="pstack seat")
    parser.add_argument("--timeout", type=int, default=3600, help="seconds before the seat is killed")
    return parser.parse_args()


def build_command(args: argparse.Namespace, brief: str) -> list[str]:
    command = ["opencode", "run", "--archived", "--format", "json", "--model", args.model, "--title", args.title]
    command += ["--agent", "plan"] if args.readonly else ["--auto"]
    if len(brief) > MAX_INLINE_BRIEF:
        return command + ["--file", str(args.brief.resolve()), "Follow the attached brief exactly."]
    return command + [brief]


def summarize(events: list[dict]) -> tuple[list[str], list[str], dict]:
    texts: list[str] = []
    errors: list[str] = []
    stats = {"tool_calls": 0, "session": None, "input_tokens": 0, "output_tokens": 0}
    for event in events:
        part = event.get("part") or {}
        stats["session"] = stats["session"] or event.get("sessionID")
        kind = event.get("type")
        if kind == "text" and part.get("text"):
            texts.append(part["text"].strip())
        elif kind == "tool_use":
            stats["tool_calls"] += 1
        elif kind == "step_finish":
            tokens = part.get("tokens") or {}
            stats["input_tokens"] += tokens.get("input", 0)
            stats["output_tokens"] += tokens.get("output", 0)
        elif kind == "error" or "error" in event:
            errors.append(json.dumps(event.get("error", event))[:2000])
    return texts, errors, stats


def main() -> int:
    args = parse_args()
    if shutil.which("opencode") is None:
        print("opencode is not on PATH. Install OpenCode and log in, or drop this seat and say so.", file=sys.stderr)
        return 3
    if not args.dir.is_dir() or not args.brief.is_file():
        print(f"--dir must be a directory and --brief a file: {args.dir}, {args.brief}", file=sys.stderr)
        return 2

    brief = args.brief.read_text(encoding="utf-8")
    raw_path = args.out.with_suffix(args.out.suffix + ".jsonl")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(
            build_command(args, brief),
            cwd=args.dir,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=args.timeout,
        )
        stdout, stderr, returncode = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as expired:
        stdout = expired.stdout.decode() if isinstance(expired.stdout, bytes) else (expired.stdout or "")
        stderr, returncode = f"timed out after {args.timeout}s", 124

    raw_path.write_text(stdout, encoding="utf-8")
    events = []
    for line in stdout.splitlines():
        if line.strip().startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    texts, errors, stats = summarize(events)

    failed = returncode != 0 or not texts or bool(errors)
    header = (
        f"<!-- opencode seat: model={args.model} readonly={args.readonly} exit={returncode} "
        f"session={stats['session']} tool_calls={stats['tool_calls']} "
        f"tokens_in={stats['input_tokens']} tokens_out={stats['output_tokens']} raw={raw_path} -->\n\n"
    )
    body = "\n\n".join(texts)
    if failed:
        tail = "\n".join(stderr.strip().splitlines()[-20:])
        body = f"SEAT FAILED (exit {returncode}).\n\nErrors: {errors or 'none reported'}\n\nstderr tail:\n{tail}\n\n{body}"
    args.out.write_text(header + body + "\n", encoding="utf-8")
    print(f"{'FAILED' if failed else 'OK'} {args.model} -> {args.out} (tool calls {stats['tool_calls']})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
