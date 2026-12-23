# Atliq AI product brief: <Pradeep Reddy>

## 1. The platform on one page

| Part | What it does | Who or what calls it | What it depends on |
|---|---|---|---|
| **Enterprise RAG** | Ingests docs (folder, crawl, upload), chunks/indexes them, and serves hybrid/vector/keyword search, cited answers, and MCP (`:8701`). | Browser users (`/rag/ui`), REST/MCP clients, AgentBuilder (`http://rag:8701`), Platform home. | `atliq-sdk`, Postgres + `pgvector` (`rag` DB), blob volume, `atliq-ui` CSS, embedding/LLM provider (or `hash`/`stub`). |
| **AgentBuilder** | Defines, validates, hosts, and supervises tool-calling workflow agents and code projects with human approval pauses (`:8702`). | Console users (`/builder/`), REST API, `atliq-sdk` clients, Platform home. | `atliq-sdk`, Postgres (`agentbuilder` DB), `/data` volume, `atliq-ui` React, RAG, external REST/MCP tools, LLM (or `mock`). |
| **SDK (`atliq-sdk`)** | Core Python engine and client library for agents, workflows, guardrails, approvals, custom RAG pipelines, and CI evals. | Developers, CI evals, exported repos, and internally RAG + AgentBuilder. | Python 3.10+, optional extras (`postgres`, `rag`, `docling`, `mcp`, `otel`, `cli`), configured model/API endpoints. |
| **Design system (`atliq-ui`)** | Shared monochrome UI kit shipping a CSS/JS bundle (`atliq-ui-css`) and React 18 components (`@atliq/ui`). | RAG & Platform (Jinja2/HTMX via CSS kit); AgentBuilder console (React). | Vendored `woff2` fonts and local CSS/JS (no CDN); React 18 + TS for `@atliq/ui`. |
| **Platform and gateway** | Nginx gateway (`:8700`) exposes one origin; Platform (`:8703`) runs sign-in, signed session cookies, and the home page. | Browsers and API clients calling `http://localhost:8700`. | Nginx config, `PLATFORM_SESSION_KEY`, and internal services (`rag`, `agentbuilder`, `platform`). |

**How a request travels:** A user signs in at the nginx gateway (`:8700`), which routes `/login` to Platform (`:8703`) to issue a signed cookie trusted by `/rag` and `/builder`. When an AgentBuilder (`:8702`) run starts, `atliq-sdk` executes each step—calling RAG (`http://rag:8701`) or REST/MCP tools—and checkpoints in Postgres if a human approval pause triggers. RAG queries Postgres + `pgvector` with SQL metadata filters and returns cited excerpts back to the agent or caller through the gateway.

---

## 2. What each product is for, and not for

**Enterprise RAG**
- **Suits:** (1) Cited Q&A/search over internal PDF/DOCX/Markdown/HTML/XLSX; (2) Shared knowledge backend for AgentBuilder or MCP clients; (3) Lightweight single-node hybrid search exportable to `atliq-sdk`.
- **Does not suit:** (1) Regulated policy stores needing version history or validity/expiry dates; (2) Range, negation (`NOT`), or cross-key `OR` filters and built-in reranking; (3) Scanned-PDF OCR/tables (without custom `docling`), graph retrieval, or RAG-enforced end-user RBAC.

**AgentBuilder**
- **Suits:** (1) Human-in-the-loop approval workflows with durable checkpoints; (2) Rapidly hosting schema-validated REST/MCP/RAG spec agents with budgets and history; (3) Pairing a visual editor with `atliq-sdk` code projects and CI evals.
- **Does not suit:** (1) Scheduled, webhook, queue, or event-triggered automations or native SOAP tools; (2) In-console staging, peer review, canary rollouts, or eval-gated publishing; (3) Hardened multi-tenant sandboxes, SSO/group approver directories, or multi-node HA.

---

## 3. Claims I checked

| Claim | Source | How I checked | Result |
|---|---|---|---|
| Re-ingesting a file with the same `external_id` overwrites without version/date checks. | RAG docs | API (`curl` on `handbook`: v2 2025 then v1 2023 under `dummy-refund-policy`). | **Held** — `202` on same `doc_id`; v2 query returned `[]`. |
| UI dropzone upload replaces an existing doc when re-uploading a changed file. | Assumption | Code (`pipeline_tabs.py`, `ingest/documents.py`). | **Failed** — dropzone omits `external_id`, creating a duplicate doc. |
| Metadata filters only support `is` and `any of` (no negation). | RAG docs | Screen (Search lab on `handbook`, query `"How many days of annual leave do employees get"`, `format = =!pdf`). | **Held** — dropdown has only `is`/`any of`; returned `0 results`. |
| Search lab blocks searches when the query box is blank. | Live UI | Screen (Search lab with filter set and empty query). | **Held** — `"This request cannot run — Type a query first"`. |
| Saving in AgentBuilder publishes live immediately with no staging/eval gate. | AgentBuilder About | Screen (`Refund with approval` / `approval-demo`: set `MAX TOKENS = 100` on `classify`, clicked **Save and publish**). | **Held** — jumped straight from `V3 LIVE` to `V4 LIVE`. |
| Only nginx publishes host port `8700`; backend services stay internal. | Platform docs | Code (`compose.yml`). | **Held** — only `gateway` publishes `8700`. |
| RAG and AgentBuilder share one Postgres (`pgvector:pg16`) and one session key. | Platform docs | Code (`compose.yml`, `.env`). | **Held** — `rag` & `agentbuilder` DBs; shared `PLATFORM_SESSION_KEY`. |
| Local dev uses offline stand-in models (`hash`, `stub`, `mock`), not live LLMs. | Docs / `.env` | Code (`atliq-platform/.env`). | **Held** — `EMBEDDING_MODEL=hash`, `RAG_LLM_MODE=stub`, `LLM_MODE=mock`. |

*Not tested live:* live LLM/embedding providers, `docling` OCR/tables, MCP client calls, CI SDK evals, and clicking **History** restore on `V3` (saw the button, did not verify restore live).

---

## 4. Three limits, proved

1. **RAG — No document versioning or validity dates:** *WHEN* uploading older `v1 (2023)` over `v2 (2025)` → *THEN* system blocks overwrite. **Result:** `POST /rag/v1/collections/handbook/documents` with same `external_id` returned `202` on the same `doc_id` (`doc_01MAGN4S0VVXYC2KEH3CYREZ12`); `POLICY_V2_2025_CURRENT` returned `[]` and `POLICY_V1_2023_OUTDATED` went live. **Client consequence:** Promise clean in-place updates via `external_id` when upstream systems control versions; do not promise version history, validity dates, or overwrite protection.
2. **RAG — Equality and `any of` filters only:** *WHEN* filtering `handbook` where `format` is not `pdf` → *THEN* return all non-PDF matches. **Result:** Dropdown only has `is` and `any of`; `format = =!pdf` matched literally and returned `0 results — Nothing matched` (`7 ms`). **Client consequence:** Promise explicit `is` / `any of` filtering; do not promise negation, ranges, or cross-key `OR` out of the box.
3. **AgentBuilder — Saving publishes immediately:** *WHEN* updating `MAX TOKENS` to `100` on `classify` in `approval-demo` and clicking **Save and publish** → *THEN* change stays in staging for eval. **Result:** Modal warned *"Saving creates version 4 and makes it live immediately"*; agent switched directly from `V3 LIVE` to `V4 LIVE`. **Client consequence:** Promise schema-validated updates, manual **History** rollback, and CI SDK evals; do not promise console staging, peer review, canary rollouts, or eval-gated publishing.

---

## 5. Questions I would ask before promising a client anything

1. **Document lifecycle:** Do you need version history or expiry dates, and can your upstream CMS guarantee only the approved version is pushed per `external_id`?
2. **Filtering:** Do users need date/numeric ranges, exclusions (`NOT`), or cross-field `OR`, or can filters use explicit `is` / `any of` allow-lists?
3. **Parsing & access:** Are PDFs scanned or table-heavy (needing OCR/`docling`), and do you need per-user RBAC enforced by a calling app via metadata filters?
4. **Release governance:** Do you require staging, review, or eval gates before live agent changes—and can your team run `atliq-sdk` evals in CI?
5. **Triggers & integrations:** Are runs always API/chat-started calling REST/MCP tools, or do you need cron/webhook/queue triggers or SOAP services?
6. **Security & SLA:** What are your HA/uptime SLAs (vs. single-node), SSO/group approver needs, secret-manager policies, and code-sandboxing requirements?

---

## AI-use log

### Three prompts that taught me the most
1. `"Go through the code and explain each block step by step with architecture diagram"`
2. `"Generate System design and architecture diagram for the "`
3. `"debug the issues of the docker compose "`


### Where the AI was wrong, vague, or too confident—and how I caught it
- **Miss:** The AI's initial `curl` commands assumed my shell was in `atliq-week1` (`@test-files/...`) and used `-s`, silently suppressing curl file-not-found errors so both uploads did nothing. Earlier, it also suggested `max_tokens` in an example without verifying the exact live step/field on `approval-demo`.
- **How I caught it:** Running the commands live showed empty `POST` output and `results: []` on follow-up queries; checking my working directory (`atliq-platform`), switching to `-sS` with `../../test-files/...`, and inspecting the live **Refund with approval** editor (`classify` → `MAX TOKENS`) exposed and fixed both issues.
