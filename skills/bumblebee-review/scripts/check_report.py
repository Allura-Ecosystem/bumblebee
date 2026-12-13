"""Check a Sakura report from stdin. Return scores and guidance, never the input."""
import json
import re
import subprocess
import sys
from pathlib import Path

HEADINGS = ("Sakura Marginalia", "What we checked", "What the evidence shows",
            "What still needs a check", "What to do next")
MAX_LENGTH = 32000
UNAVAILABLE = {"status": "unavailable", "message": "The local reading check could not run."}


def check_report(draft, grade):
    """Score visible prose and the final numbered list separately."""
    sections = []
    for line in draft.splitlines():
        line = line.strip().lstrip("#").strip().replace("**", "").replace("__", "")
        if not line:
            continue
        if line.rstrip(":") in HEADINGS:
            sections.append((line.rstrip(":"), []))
        elif not sections:
            return {"status": "revise", "message": "Start with Sakura Marginalia on its own line."}
        else:
            sections[-1][1].append(line)

    if [name for name, _ in sections] != list(HEADINGS) or any(not lines for _, lines in sections):
        return {"status": "revise", "message": "Include a lead and text under each heading in order.",
                "headings": HEADINGS}

    actions = []
    for line in sections[-1][1]:
        match = re.fullmatch(r"\d+[.)]\s+(.+)", line)
        if not match:
            return {"status": "revise", "message": "End with numbered steps, one per line."}
        actions.append(match.group(1))
    if not 1 <= len(actions) <= 3:
        return {"status": "revise", "message": "Give one to three actions."}

    prose = [line for _, lines in sections[:-1] for line in lines]
    if any(not re.search(r"[a-zA-Z]", line) for line in prose + actions):
        return {"status": "revise", "message": "Use words in each section and step."}
    scores = {"report": grade(" ".join(prose + actions)), "actions": grade(" ".join(actions))}
    hard = [name for name, score in scores.items() if score > 6.0]
    result = {"status": "revise" if hard else "pass",
              "grades": {name: round(value, 3) for name, value in scores.items()},
              "action_count": len(actions)}
    if hard:
        result["message"] = ("Simplify " + " and ".join(hard)
                             + ". Split long sentences. Use short words. Keep facts and limits. Recheck.")
    return result


def checker_command():
    # A sandbox may read installed packages but cannot take a uv cache lock.
    env = Path.home() / ".local" / "share" / "sakura-marginalia" / "readability"
    python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    args = ["-I", str(Path(__file__).resolve()), "--cached"]
    if python.is_file():
        return [str(python), *args]
    return ["uv", "run", "--no-config", "--offline", "--no-python-downloads",
            "--no-project", "--with", "textstat==0.7.13", "python", *args]


def main():
    try:
        from textstat import flesch_kincaid_grade
    except ImportError:
        if "--cached" not in sys.argv:
            try:
                cached = subprocess.run(checker_command(), timeout=12, capture_output=True)
                if cached.returncode in (0, 1) and cached.stdout:
                    sys.stdout.buffer.write(cached.stdout)
                    return cached.returncode
            except (OSError, subprocess.TimeoutExpired):
                pass
        print(json.dumps(UNAVAILABLE))
        return 2

    draft = sys.stdin.read(MAX_LENGTH + 1)
    if len(draft) > MAX_LENGTH:
        print(json.dumps({"status": "revise", "message": "Shorten the report before checking."}))
        return 1
    result = check_report(draft, flesch_kincaid_grade)
    print(json.dumps(result))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
