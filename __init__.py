"""Sakura Marginalia report review and local reading checks for Hermes."""

import json
import re
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent / "skills" / "bumblebee-review"
CHECKER = SKILL / "scripts" / "check_report.py"
TOOL = "sakura_check_report"


def check(draft):
    try:
        run = subprocess.run(
            [sys.executable, "-I", str(CHECKER)], cwd=SKILL,
            input=draft, capture_output=True, encoding="utf-8", timeout=16,
        )
        if run.returncode in (0, 1):
            return json.loads(run.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    return {"status": "unavailable", "message": "The local reading check could not run."}


def check_draft(args, **kwargs):
    draft = args.get("draft")
    if not isinstance(draft, str):
        return json.dumps({"status": "revise", "message": "Supply the whole report as text."})
    return json.dumps(check(draft))


def check_final(response_text="", **kwargs):
    # Leave unrelated chats and short follow-ups alone.
    if not re.match(r"^[#*\s_]*Sakura Marginalia[*_ \t]*\r?\n", response_text):
        return None
    result = check(response_text)
    if result["status"] == "pass":
        return None
    if result["status"] == "unavailable":
        note = "Draft. The reading check could not run."
    else:
        note = "Draft. This report still needs a plain language or format edit."
    return f"**{note}**\n\n{response_text}"


def register(ctx):
    ctx.register_skill(
        "bumblebee-review", SKILL / "SKILL.md",
        description="Review a Bumblebee or Cloudflare report. Check the draft with sakura_check_report.",
    )
    ctx.register_tool(
        name=TOOL, toolset="bumblebee", handler=check_draft,
        schema={
            "description": "Check a Sakura Marginalia report before sending it. Revise and recheck until it passes.",
            "parameters": {
                "type": "object",
                "properties": {"draft": {"type": "string", "description": "The full report as Markdown."}},
                "required": ["draft"],
                "additionalProperties": False,
            },
        },
    )
    ctx.register_hook("transform_llm_output", check_final)
