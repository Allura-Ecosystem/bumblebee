"""Expose the Sakura Marginalia report review skill to Hermes."""

from pathlib import Path


def register(ctx):
    skill = Path(__file__).parent / "skills" / "bumblebee-review" / "SKILL.md"
    ctx.register_skill("bumblebee-review", skill, description="Review an existing Cloudflare audit or Bumblebee report with Sakura Marginalia.")
