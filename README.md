# Sakura Marginalia

<img src="assets/sakura-marginalia.png" width="96" height="96" alt="A cream report page with a dark Siamese ear and a pink petal bookmark.">

Sakura Marginalia turns existing Perplexity Bumblebee scans and Cloudflare code audits into plain-language reports. Version 0.2.1 checks the reading level of each English report and its action list separately. Both must score at or below grade six to pass.

Sakura is a Siamese cat whose name means cherry blossom. Her petal marks the place in a report where you can check a finding. Give this Allura plugin a report from Perplexity’s Bumblebee scanner or Cloudflare’s security-audit skill. Sakura points to the package or line of code behind a claim and tells you where the evidence runs out.

> **AI-Assisted Documentation** — this guide was prepared with AI assistance. Source code and current runtime evidence remain authoritative.

## Install and use

Sakura Marginalia uses the install ID `bumblebee` on Claude Code, Codex, and Hermes.

| Platform | 0.2.1 test coverage |
|---|---|
| Codex | Live report review and reading check |
| Hermes | Live report review and reading check |
| Claude Code | **Compatibility tested only** — installation, skill discovery, and local reading checks |

### Set up the reading check once

Use Python 3 with `textstat` 0.7.13. If your host already has it, skip this step. For a sandbox with a read-only package cache, create a separate Python environment outside the sandbox. On Linux or macOS with [uv](https://docs.astral.sh/uv/), run these commands from your terminal.

```sh
uv venv --no-project "$HOME/.local/share/sakura-marginalia/readability"
uv pip install --python "$HOME/.local/share/sakura-marginalia/readability/bin/python" textstat==0.7.13
```

The checker finds this environment automatically. It can also use a prepared offline uv cache if the host lets uv lock the cache. The checker reads draft text locally. Your chosen AI host still handles the report you give it.

### Claude Code

In Claude Code, add the Allura marketplace, install the plugin, then open the review command.

```text
/plugin marketplace add Allura-Ecosystem/allura-plugins
/plugin install bumblebee@allura-ecosystem
/bumblebee:bumblebee-review
```

### Codex

```sh
codex plugin marketplace add Allura-Ecosystem/allura-plugins
codex plugin add bumblebee@allura-ecosystem
```

Start a new chat and select the `bumblebee-review` skill, or ask Sakura Marginalia to review a report you provide.

### Hermes

Install the native plugin from the Allura catalog into your selected Hermes profile.

```sh
hermes plugins install "https://github.com/Allura-Ecosystem/allura-plugins.git#bumblebee" --enable
```

Ask Hermes to use `bumblebee:bumblebee-review` with your report. The plugin registers a read-only review skill, a local draft checker and a final check for branded reports.

### Review a Bumblebee report

Attach a scan summary and ask this question.

> Use Sakura Marginalia to review this Bumblebee report from my machine. What should I do next?

The report opens with the result, lists what the scan covered, and explains what the evidence leaves open. It ends with one to three actions. For example, if the scan found no matches, compare the folders it checked with the folders where you keep your tools. A scan can miss software in other places and risks outside its lists.

### How the reading check works

Sakura checks English reports and their numbered steps against a sixth-grade target. She revises difficult text up to three times. The checker scores visible prose, including the lead and actions, and scores the actions separately. It skips the title, section headings and list numbers. Both Flesch–Kincaid estimates must be at most 6.0. The score measures reading difficulty. Check the facts and suggested actions against the source too.

Hermes uses `sakura_check_report`. Claude Code and Codex run the same [local checker](skills/bumblebee-review/scripts/check_report.py) when local commands are available. A draft label means a check failed or could not run. If the checker is unavailable, complete the setup above and ask Sakura to check the draft again. Hermes also checks the final branded reply and flags failures. Streaming clients may display text before that final check.

### Review a Cloudflare report

Give Sakura a finished `FINAL-REPORT.md` or `final.json` from a full Cloudflare audit, or the deeper audit’s `REPORT.md` or `findings.json`. Include coverage notes if you have them.

> Which issues did the code audit confirm? Which still need a check? Explain what we should do next.

You can also supply a Bumblebee report. Sakura labels findings from code and observations from the machine separately. If a name appears in both, she asks which build is installed and whether the reported conditions apply.

### What to ask Sakura

Try one of these prompts with your report.

- Review this Bumblebee summary. What does it cover, and how current is the inventory?
- This batch was held. What reason does the report give, and what can I still learn from it?
- Trace this finding to its package, version, and advisory. What has the server verified, and what evidence is missing?

The [review skill](skills/bumblebee-review/SKILL.md) returns findings, source references, reported status, uncertainty, and missing evidence. It can also use an existing authorized read-only connector. It does not install packages, mint credentials, ingest records, promote batches, or remediate endpoints.

## What a review can establish

| Evidence state | How the review treats it |
|---|---|
| Fresh, complete inventory | Describe the server-reported scope and freshness |
| Known-empty inventory | Report the explicit empty result with its scope |
| Stale data | State its age and the need for refreshed evidence |
| Held or partial scan | Describe available findings without replacing current inventory |
| Endpoint-asserted finding | Keep the claim qualified until server authority evidence supports it |
| Server-verified exposure | Require package, version, and advisory-catalog matching evidence |

Missing evidence is not a clean security result. A previous review is not a new scan. Reuse context only while scope, source revision, profile, evidence, and permissions still match. See [workflow evaluation](docs/workflow-evaluation.md) for the `0.1.1` review contract.

## How it works

```text
Supplied scan or exposure evidence
  → Review scope, source, freshness, and reported state
  → Distinguish verified findings from incomplete claims
  → Draft findings and next steps, check reading level and revise
```

This flow describes the installed skill. The optional server architecture below has additional deployment and authorization requirements.

## Server integration reference

The Allura implementation lives in [`Allura_Memory`](https://github.com/Allura-Ecosystem/Allura_Memory), not this repository. It wraps the pinned upstream [`perplexityai/bumblebee`](https://github.com/perplexityai/bumblebee) scanner with source enrollment, scan leases, ingestion checks, stored evidence, and exposure matching. Current deployment and endpoint access must be verified separately.

Paths below are relative to `src/lib/bumblebee/` in Allura Memory:

| Stage | Source | Responsibility |
|---|---|---|
| Source enrollment | `source-authority.ts` | Bind scanner pin, scope, classification, and redaction policy |
| Lease issuance | `lease-authority.ts` | Separate runner authority from short-lived ingestion credentials |
| Secure ingestion | `ingest-pipeline.ts` | Check transport, authentication, bounded input, replay, and conflicts |
| Record validation | `batch-conformance.ts` | Validate NDJSON, identifiers, counts, and sanitized records |
| Snapshot decision | `promotion-engine.ts` | Decide whether a batch becomes inventory or remains held evidence |
| Exposure matching | `finding-authority.ts` | Match reported findings to package, version, and advisory evidence |

“Promotion” in this server reference means a scan snapshot becoming inventory. It does not grant an agent permission to promote Allura semantic memory or to invoke this server operation through the review skill.

### Code location

| Surface | Path in Allura Memory |
|---|---|
| Core library | `src/lib/bumblebee/` |
| API routes | `src/app/api/plugins/bumblebee/{runs,ingest}/` |
| Curator UI | `src/components/bumblebee/surfaces.tsx` |
| Tests | `src/lib/bumblebee/__tests__/` |
| Planning records | `_bmad/bmm/planning/epic-26-*.md` |

Additional implementation modules cover credential bootstrap and tenant transactions (`lease-repository.ts`), atomic receipts and records (`batch-store.ts`), inventory freshness (`staleness.ts`), and exposure persistence (`exposure-store.ts`). See [architecture and data flow](docs/architecture.md).

### Upstream scanner pin

| Field | Value |
|---|---|
| Repository | `perplexityai/bumblebee` |
| Tag | `v0.1.2` |
| Commit | `cc57710eeaf685e7b89924a36c8583cad0a378fe` |
| Tree | `985f57cf1749c15561c886c4476f10950ffa9cae` |
| Schema version | `0.1.0` |
| Upstream license | Apache-2.0 |

The server's `upstream-contract.ts` declares this pin. The plugin package itself is MIT licensed; see [LICENSE](LICENSE).

## Validation and release limits

The repository packages the review instructions, command, manifests, and documentation. Review its [workflow evaluation](docs/workflow-evaluation.md) and the catalog's [validation guide](https://github.com/Allura-Ecosystem/allura-plugins#validation) when releasing changes.

Current server readiness, runtime installation, and endpoint state require evidence from the relevant deployment. The server feature flag is default-off and requires exact `BUMBLEBEE_MODULE_ENABLED=true`; installing the review plugin does not set it.

## Further reading

- [Framework mapping](docs/framework-mapping.md)
- [Architecture and data flow](docs/architecture.md)
- [Transport and authentication](skills/bumblebee-review/references/transport.md)
- [Upstream pin and schema](skills/bumblebee-review/references/upstream-pin.md)
- [State and promotion](skills/bumblebee-review/references/state-model.md)
- [Security and privacy](skills/bumblebee-review/references/security.md)
