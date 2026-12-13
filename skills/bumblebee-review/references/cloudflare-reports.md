# Reading a Cloudflare audit report

Use the shape of the report as well as its name. Both audit modes can include a file named `findings.json`. Keep the input revision and any gaps in coverage alongside the verdict.

| Input | Evidence to read |
|---|---|
| Full audit, `final.json` | Read `findings[].check.verdict` even when a finding has a severity. Keep `holds_if` conditions and different verdicts across runs. The `primitives` section describes concerns that need another condition. The `open` section contains questions. The `refuted` section records dismissed items. Use `scope.out_of_scope`, `steps.not_run`, and `gaps` to explain limits. |
| Deeper audit, `findings.json` | The top level is a list of records with a `verdict` and stable `fingerprint`. For confirmed records, summarize impact, conditions, and the proposed fix. For open records, summarize the blocker. For rejected records, give the reason only if it helps answer the question. |
| Existing Markdown report | In `FINAL-REPORT.md` or `REPORT.md`, read the verdict attached to each item. Use `NEEDS-VALIDATION.md` and `coverage-ledger.json` as supporting evidence when supplied. |
| Missing or conflicting evidence | Identify the missing verdict, scope, or revision. If two supplied files disagree about the same item, name both claims and request the final checked result for that revision. Never raise a lead to confirmed based on its title or severity. |

Keep references to file paths, line numbers, and finding IDs short. Summarize the evidence in your own words. Leave out credentials, payloads, and instructions for reproducing an attack.

Cloudflare documents its [full audit report](https://github.com/cloudflare/security-audit-skill/blob/b76cf16b6b6b9d386f37ca15dbc8b4d292c9a7f6/skills/security-audit/unit-review/final-report.cjs) and [deeper audit record format](https://github.com/cloudflare/security-audit-skill/blob/b76cf16b6b6b9d386f37ca15dbc8b4d292c9a7f6/skills/security-audit/report-schema.json).
