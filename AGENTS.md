# Agent Instructions

Welcome to the **gooaye-agent** codebase. This repository contains the Gooaye (股癌) knowledge base, data processing pipeline, and progressive agent skill.

---

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues for `huijoson/gooaye-agent` using the `gh` CLI. See [`docs/agents/issue-tracker.md`](docs/agents/issue-tracker.md).

### Triage labels

Canonical 5-role triage label vocabulary. See [`docs/agents/triage-labels.md`](docs/agents/triage-labels.md).

### Domain docs

Single-context layout with [`CONTEXT.md`](CONTEXT.md) and [`docs/adr/`](docs/adr/) at the repository root. See [`docs/agents/domain.md`](docs/agents/domain.md).

---

## Architecture & Conventions

1. **Domain Context**: Always consult [`CONTEXT.md`](CONTEXT.md) for domain glossary, deep module boundaries, and heading defect rules.
2. **Progressive Skill**: The agent skill is defined at [`.agents/skills/gooaye/SKILL.md`](.agents/skills/gooaye/SKILL.md). It operates with near-zero idle token cost and follows a two-stage retrieval protocol.
3. **Data Pipeline**: Core data extraction, heading quality validation, and synthesis code resides in `.work/`.
4. **External Stock Research Vault (optional)**: For stock, company, sector, or macro tasks, also consult the external Obsidian vault at the path in env var `MY_STOCK_RESEARCH_OBSIDIAN` if set, otherwise `D:\MyStockResearchObsidian`. Consult it ONLY if it exists; if missing, skip silently and never fail the task. Read-only: never write back to the vault, and never copy its content into this repo or a PR. Lookup targets: `02_Companies/` (per-ticker), `03_Macro_and_Sectors/` (sector/theme), `01_Daily/` (recent). Markdown files only, 1–3 files max; exclude `.git/`, `.obsidian/`, attachments, CSV/JSON, and batch data. Cite file name + note date; dated notes are not live prices or news.
