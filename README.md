# Atliq AI — Week 1 Assignment Submission (`atliq-week1`)

This folder contains the Week 1 Forward Deployed Engineering (FDE) assignment deliverables exploring the **Atliq AI** platform (**Enterprise RAG**, **AgentBuilder**, **atliq-sdk**, **atliq-ui**, and the **Platform/Gateway** stack).

---

## Submission Contents

| File / Folder | Description |
|---|---|
| [product-brief.md](product-brief.md) | **Part 3 — Atliq AI Product Brief** (≤ 2 pages) + **AI-use log**: platform architecture on one page, product fit/non-fit, 8 verified claims, 3 proven limits, client discovery questions, and AI-use reflection. |
| [pass3-find-the-edges.md](pass3-find-the-edges.md) | **Pass 3 — Find the Edges**: detailed `WHEN / THEN` scenarios, live API/UI test results, screenshots, and FDE client-promise one-liners across Enterprise RAG and AgentBuilder. |
| [atliq-architecture.png](atliq-architecture.png) | High-level system architecture diagram of the Atliq AI platform and request flow. |
| [approval-demo-v3/](approval-demo-v3/) | Exported `approval-demo` AgentBuilder workflow project (`Refund with approval`). |
| [test-files/](test-files/) | Dummy Markdown policy files (`refund-policy-v2-2025.md` and `refund-policy-v1-2023.md`) used to test and prove the RAG document versioning limitation. |
| Evidence screenshots | `image.png` (RAG Search Lab filter test), `Pasted Graphic 1.png`, `Pasted Graphic 2.png`, `Pasted Graphic 3.png` (AgentBuilder immediate publish test). |

---

## Summary of Key Findings

### 1. Platform Architecture
- **Single origin via Nginx Gateway (`:8700`):** Exposes one host port and routes to **Platform (`:8703`)** (sign-in & signed session cookies), **Enterprise RAG (`:8701`)**, and **AgentBuilder (`:8702`)**.
- **Shared Core:** Both products run on `atliq-sdk`, share one Postgres (`pgvector:pg16`) container with separate `rag` and `agentbuilder` databases, and share the `atliq-ui` monochrome design system.

![Atliq AI Platform Architecture](atliq-architecture.png)

### 2. Three Proven Product Limits (Pass 3)
1. **Enterprise RAG — No document versioning or validity dates:** Re-uploading an older policy (`v1 / 2023`) under the same `external_id` (`dummy-refund-policy`) returned `202 Accepted` on the exact same `doc_id` and silently replaced the newer `v2 / 2025` document without warning.
2. **Enterprise RAG — Equality (`is`) and `any of` filters only:** The Search lab filter dropdown has no negation (`!=` / `is not`), range, or cross-key `OR` operators; entering `=!pdf` created a literal equality chip (`format = =!pdf`) and returned `0 results — Nothing matched` on a valid Hybrid query.
3. **AgentBuilder — Saving publishes immediately:** Updating `MAX TOKENS` to `100` on the `classify` step of **Refund with approval** (`approval-demo`) and clicking **Save and publish** pushed the agent directly from `V3 LIVE` to `V4 LIVE` with no staging, peer review, or in-console evaluation gate (rollback is manual via **History**).

---

## Reproducing Locally

The upstream platform stack runs from `atliq/atliq-platform` (excluded from this repo via `.gitignore`):

```bash
cd atliq/atliq-platform
make keys   # generates .env with PLATFORM_SESSION_KEY
make up     # starts gateway (:8700), platform, rag, agentbuilder, postgres
```

Then open `http://localhost:8700` (local dev credentials `admin` / `admin`):
- Enterprise RAG: `http://localhost:8700/rag/ui`
- AgentBuilder Console: `http://localhost:8700/builder/`
