# Pass 3 — Find the Edges

> **Goal:** Identify three documented limitations across Enterprise RAG and AgentBuilder (at least one from each product), write a reasonable client `WHEN / THEN` expectation, test each live with evidence, and state what we would and would not promise a client.

---

## Edge 1 — Enterprise RAG: No Document Versioning or Validity Dates

**Product:** Enterprise RAG (`http://localhost:8700/rag/ui/about/known-limitations`)

**Known Limitation:**
> No document versioning or validity dates. Re-ingesting a changed file replaces the previous version.

**Client Expectation (`WHEN / THEN`):**
- **WHEN** I upload an older version of an existing document
- **THEN** the system identifies it as an older version and does not allow it to replace the existing document

**What Actually Happened (Live Test on Pipeline `handbook`):**
1. **Baseline (`v2 / 2025`):** Uploaded `refund-policy-v2-2025.md` (`version: 2.0`, `effective_date: 2025-06-01`) with `external_id: dummy-refund-policy`. The API returned `202 Accepted` with `document.id: doc_01MAGN4S0VVXYC2KEH3CYREZ12`, and keyword search for `POLICY_V2_2025_CURRENT` returned the 2025 policy (30-day refund window, `$250` auto-approval).
2. **Trigger (`v1 / 2023`):** Uploaded `refund-policy-v1-2023.md` (`version: 1.0`, `effective_date: 2023-01-15`) using the **same** `external_id: dummy-refund-policy`. The API returned `202 Accepted` on the **exact same `document.id`** (`doc_01MAGN4S0VVXYC2KEH3CYREZ12`) with no warning or version/date validation, overwriting metadata to `version: 1.0`, `effective_date: 2023-01-15`.
3. **Result:** Searching `POLICY_V2_2025_CURRENT` immediately returned `"results": []` (the newer 2025 document was gone), while searching `POLICY_V1_2023_OUTDATED` returned the outdated 2023 policy (14-day window, `$50` auto-approval).

**Evidence (Live API Responses):**

*Step 1 — Baseline upload (`v2 / 2025`) & verification:*
```http
HTTP/1.1 202 Accepted
x-request-id: req_01MAGN4S0EWCHHD8AW2EF0HWGJ

{"document":{"id":"doc_01MAGN4S0VVXYC2KEH3CYREZ12","external_id":"dummy-refund-policy","title":"Dummy Refund Policy","metadata":{"version":"2.0","effective_date":"2025-06-01"},"status":"processing"},"duplicate":false}
```
```json
{
  "query": "POLICY_V2_2025_CURRENT",
  "mode": "keyword",
  "results": [
    {
      "chunk_id": "chk_01MAGN4S1FS8XZJ306MC7RKCG7",
      "document_id": "doc_01MAGN4S0VVXYC2KEH3CYREZ12",
      "section": "Dummy Refund Policy (Version 2.0) > Refund Rules (2025 Update)",
      "text": "- Customers may request a full refund within 30 days of purchase.\n- Refunds up to $250 are automatically approved.\n- Unique marker for testing: POLICY_V2_2025_CURRENT",
      "metadata": {
        "version": "2.0",
        "effective_date": "2025-06-01"
      }
    }
  ]
}
```

*Step 2 — Re-uploading older version (`v1 / 2023`) with the same `external_id`:*
```http
HTTP/1.1 202 Accepted
x-request-id: req_01MAGN5TZS0FSAWEBG0MF247TQ

{"document":{"id":"doc_01MAGN4S0VVXYC2KEH3CYREZ12","external_id":"dummy-refund-policy","title":"Dummy Refund Policy","metadata":{"version":"1.0","effective_date":"2023-01-15"},"status":"processing"},"duplicate":false}
```

*Step 3 — Post-overwrite queries (v2 gone, outdated v1 live):*
```json
{"query":"POLICY_V2_2025_CURRENT","mode":"keyword","results":[],"took_ms":1}
```
```json
{
  "query": "POLICY_V1_2023_OUTDATED",
  "mode": "keyword",
  "results": [
    {
      "chunk_id": "chk_01MAGN5V0EA2M8W2GAA34DZAY0",
      "document_id": "doc_01MAGN4S0VVXYC2KEH3CYREZ12",
      "section": "Dummy Refund Policy (Version 1.0) > Refund Rules (2023 Legacy)",
      "text": "- Customers may request a refund within 14 days of purchase.\n- Refunds up to $50 are automatically approved.\n- Unique marker for testing: POLICY_V1_2023_OUTDATED",
      "metadata": {
        "version": "1.0",
        "effective_date": "2023-01-15"
      }
    }
  ]
}
```

**Client Promise (One-Liner):**
> I would promise clean in-place document updates using a stable `external_id` when your upstream system controls which version gets pushed, and I would not promise built-in version history, validity-date enforcement, or protection against an older file silently overwriting a newer one.

---

## Edge 2 — Enterprise RAG: Equality and Any-Of Filters Only

**Product:** Enterprise RAG (`http://localhost:8700/rag/ui/about/known-limitations`)

**Known Limitation:**
> Filters are equality and any-of only. There are no ranges, no negation, and no OR across different keys.

**Client Expectation (`WHEN / THEN`):**
- **WHEN** I search the `handbook` pipeline and filter for documents where `format` is not `pdf`
- **THEN** the system returns all matching documents except `pdf`

**What Actually Happened:**
- In the RAG Search lab (`http://localhost:8700/rag/ui/search`) on pipeline `handbook`, the **Metadata filters** condition dropdown only offers **`is`** and **`any of`**—there is no negation (`!=` / `is not`) operator.
- Attempting to express negation by typing `=!pdf` under `is` created a literal equality filter chip (`format = =!pdf`). Running a valid Hybrid query (`"How many days of annual leave do employees get"`) with that filter returned **`0 results` — `Nothing matched`** (`hybrid · 7 ms · handbook`), confirming it matched the literal string `"=!pdf"` instead of excluding PDFs.

**Evidence:**
![RAG Search Lab returning 0 results (Nothing matched) when attempting negation via literal filter format = =!pdf](image.png)

**Client Promise (One-Liner):**
> I would promise exact-match (`is`) and allow-list (`any of`) metadata filtering when the desired values are explicitly listed, and I would not promise negation (`not`), numeric/date range filters, or `OR` queries across different metadata keys out of the box.

---

## Edge 3 — AgentBuilder: Saving Publishes Immediately

**Product:** AgentBuilder Console (`About` page → Known limitations)

**Known Limitation:**
> Saving publishes. A saved version is live immediately. Only schema and reference validation precede it; there is no evaluation gate, staging, canary or review of changes in the console. SDK evaluations can be run in CI, not in the console. Rollback is manual.

**Client Expectation (`WHEN / THEN`):**
- **WHEN** I update `MAX TOKENS` to `100` on the `classify` step of the **Refund with approval** (`approval-demo`) agent and click **Save and publish**
- **THEN** the change stays in staging and runs an evaluation check before going live

**What Actually Happened:**
1. **Before publishing (`V3 LIVE`):** On the **Refund with approval** (`approval-demo`) agent editor, the top banner immediately warns: *"Saving publishes immediately. There is no review or staging step."* Updating `MAX TOKENS` to `100` on the `classify` LLM step passed schema validation (`0 problems`) and showed `UNSAVED CHANGES`.
2. **Publish confirmation:** Clicking **Save and publish** opened a dialog explicitly stating *"Saving creates version 4 and makes it live immediately. There is no review or staging step."* (with only an optional note field: `"Changed max tokens to 100"`).
3. **Immediately live (`V4 LIVE`):** Confirming **Save and publish** switched the agent directly from `V3 LIVE` to `V4 LIVE` with no staging environment, peer review, or evaluation gate. Reverting requires opening **History** and manually restoring version 3.

**Evidence:**
1. *Before publishing — `V3 LIVE` with `MAX TOKENS = 100` edited on `classify` (`UNSAVED CHANGES`):*
![AgentBuilder editor showing V3 LIVE and MAX TOKENS set to 100 on classify step](<Pasted Graphic 1.png>)

2. *Publish modal — confirms version 4 goes live immediately with no review or staging step:*
![Save and publish modal confirming version 4 goes live immediately](<Pasted Graphic 2.png>)

3. *Immediately after saving — agent is now `V4 LIVE` with no evaluation gate:*
![AgentBuilder editor showing V4 LIVE immediately after clicking Save and publish](<Pasted Graphic 3.png>)

**Client Promise (One-Liner):**
> I would promise fast configuration updates backed by schema validation, manual rollback via **History**, and automated SDK evaluations run in CI before promotion, and I would not promise in-console staging, peer review, canary rollouts, or automatic evaluation-gated publishing.
