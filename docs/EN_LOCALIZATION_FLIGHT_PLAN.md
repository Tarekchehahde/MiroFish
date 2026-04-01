# English localization — flight plan & task list

**Goal:** Replace user-visible Chinese (CJK) in the MiroFish **frontend** with clear English, align dates/locales where appropriate, and verify with `grep` + `npm run build`.  
**Tight point estimate:** ~7 hours of focused agent work (range ~5–10 h).  
**Policy context:** Structured LLM/tool output expectations remain per `docs/LLM_OUTPUT_POLICY.md`; this plan is **UI + client-side copy + API client comments/strings** only unless you extend to Phase 8.

**Rules for agents**

- After each phase: run **Phase verification** for that phase before checking boxes.
- If you stop mid-flight: note **Current phase** and **Last completed checkbox** at the top of your handoff message.
- Do **not** blind-delete CJK with scripts; edit in context so Vue bindings and parsers stay valid.
- Skip **`uploads/`** and user-generated artifacts.

---

## Handoff header (copy when stopping)

| Field | Value |
|--------|--------|
| Date / session | 2026-03-31 — EN localization pass (complete) |
| **Current phase** | Phase 9 done |
| **Last completed** | `P9-V1`, `P9-V2` |
| **Blockers** | Remote push: use account with write access to `666ghj/MiroFish` (403 if denied). |
| **Branch / commit** | `main` — see latest commit on this branch |

### Session log (what was finished)

- **P3** `Home.vue` — hero, workflow, upload console, script/style comments → English.
- **P4** `Process.vue` (standalone view) — graph panel, pipeline, D3 fallbacks, `toLocaleString('en-US')`, CSS comments → English.
- **P5** `Step1GraphBuild.vue`, `GraphPanel.vue`, `Step2EnvSetup.vue`.
- **P6** `Step3Simulation.vue`, `Step5Interaction.vue`; **Step4Report.vue** verified CJK-clean.
- **P7** `SimulationView.vue`, `SimulationRunView.vue`, `ReportView.vue`, `InteractionView.vue`.
- **P8** `HistoryDatabase.vue`, `graph.js`, `simulation.js`, `report.js`; shell files (`App.vue`, `MainView.vue`, `pendingUpload.js`, `api/index.js`).
- **P9** Full `frontend/` CJK scan (incl. `index.html`) clean; `npm run build` OK (Vite).

---

## Preconditions

- [ ] **P0-01** — Working tree is clean or changes committed; you know which branch you are on.
- [ ] **P0-02** — `frontend` dependencies installable (`npm install` in `frontend/` if needed).
- [ ] **P0-03** — Optional: `docs/LLM_OUTPUT_POLICY.md` read once (for wording consistency on tool/report-related labels).

---

## Phase 1 — Baseline inventory (~15 min)

**Purpose:** Confirm scope; ensure `Step4Report` is not regressed.

| ID | Task | Done |
|----|------|------|
| P1-T01 | Run CJK count: `rg '[\u4e00-\u9fff]' frontend/src --glob '*.vue' --glob '*.js' -c` (or IDE equivalent). Record total line-counts per file in a note. | [ ] |
| P1-T02 | Confirm `frontend/src/components/Step4Report.vue` has **zero** CJK matches (should already be English). If not, list mismatches as bugs. | [ ] |
| P1-T03 | List any **optional** exclusions (e.g. keep brand Chinese on Home): if none, proceed with full English. | [ ] |

**Phase verification**

- [ ] **P1-V1** — Inventory table updated (file → approx. CJK line count).

---

## Phase 2 — Global shell & navigation (~45 min)

**Purpose:** Step names and layout chrome used across routes.

| ID | Task | Done |
|----|------|------|
| P2-T01 | `frontend/src/App.vue` — all user-visible strings + comments (if team wants comments English). | [ ] |
| P2-T02 | `frontend/src/views/MainView.vue` — `stepNames`, mode labels (`graph` / `split` / `workbench`), template comments, `addLog` strings (English for consistency). | [ ] |
| P2-T03 | `frontend/src/store/pendingUpload.js` — any user-facing or stored labels. | [ ] |
| P2-T04 | `frontend/src/api/index.js` — interceptor log comments / user-visible error messages (if any). | [ ] |

**Phase verification**

- [ ] **P2-V1** — `rg '[\u4e00-\u9fff]' frontend/src/App.vue frontend/src/views/MainView.vue frontend/src/store/pendingUpload.js frontend/src/api/index.js` → no matches (if comments translated).  
- [ ] **P2-V2** — Smoke: load app shell; step labels in English.

---

## Phase 3 — Marketing / entry: Home (~60 min)

| ID | Task | Done |
|----|------|------|
| P3-T01 | `frontend/src/views/Home.vue` — hero, metrics, workflow steps, upload console strings. | [ ] |
| P3-T02 | Home — any linked UI text in nested components **if** only referenced from Home (otherwise defer to owning component). | [ ] |

**Phase verification**

- [ ] **P3-V1** — `Home.vue` CJK grep clean.  
- [ ] **P3-V2** — Smoke: open `/` (or home route); read critical CTAs in English.

---

## Phase 4 — Process / graph build (~120 min)

**Largest single view; split into sub-checks.**

| ID | Task | Done |
|----|------|------|
| P4-T01 | `frontend/src/views/Process.vue` — top nav, step title “图谱构建”, left panel headers/stats/buttons. | [ ] |
| P4-T02 | `Process.vue` — graph area states (loading / waiting / error), D3 placeholder strings (“等待图谱数据…”, “未命名”, “未知”). | [ ] |
| P4-T03 | `Process.vue` — right panel: phases 本体生成 / 图谱构建 / 完成, labels, hints, progress. | [ ] |
| P4-T04 | `Process.vue` — project info panel, status strings (`构建失败`, `初始化中`, …). | [ ] |
| P4-T05 | `Process.vue` — replace `toLocaleString('zh-CN', …)` with `en-US` (or project standard). | [ ] |
| P4-T06 | `Process.vue` — script comments (optional but recommended for handoff clarity). | [ ] |

**Phase verification**

- [ ] **P4-V1** — `Process.vue` CJK grep clean.  
- [ ] **P4-V2** — Smoke: new project → process view; English labels; graph panel still renders.

---

## Phase 5 — Step components: graph & env (~120 min)

| ID | Task | Done |
|----|------|------|
| P5-T01 | `frontend/src/components/Step1GraphBuild.vue` — UI + logs. | [ ] |
| P5-T02 | `frontend/src/components/GraphPanel.vue` — tool UI, tabs, empty states, comments as needed. | [ ] |
| P5-T03 | `frontend/src/components/Step2EnvSetup.vue` — full pass (high CJK count). | [ ] |

**Phase verification**

- [ ] **P5-V1** — Grep clean for these three paths.  
- [ ] **P5-V2** — Smoke: Step 1–2 flows; no console errors from missing keys.

---

## Phase 6 — Simulation step & report shell (~90 min)

| ID | Task | Done |
|----|------|------|
| P6-T01 | `frontend/src/components/Step3Simulation.vue` — UI strings + logs. | [ ] |
| P6-T02 | `frontend/src/components/Step4Report.vue` — **verify only** (English); fix stray CJK if P1 found issues. | [ ] |
| P6-T03 | `frontend/src/components/Step5Interaction.vue` — UI + logs. | [ ] |

**Phase verification**

- [ ] **P6-V1** — Grep clean for Step3, Step5; Step4 remains clean.  
- [ ] **P6-V2** — Smoke: open Step 3/4/5 routes if applicable.

---

## Phase 7 — Route views (wrappers) (~75 min)

**Purpose:** `SimulationView`, `SimulationRunView`, `ReportView`, `InteractionView` share patterns (mode dropdown, step name, logs).

| ID | Task | Done |
|----|------|------|
| P7-T01 | `frontend/src/views/SimulationView.vue` | [ ] |
| P7-T02 | `frontend/src/views/SimulationRunView.vue` | [ ] |
| P7-T03 | `frontend/src/views/ReportView.vue` | [ ] |
| P7-T04 | `frontend/src/views/InteractionView.vue` | [ ] |

**Phase verification**

- [ ] **P7-V1** — All four files CJK grep clean.  
- [ ] **P7-V2** — Smoke: navigate through each step wrapper; mode labels in English.

---

## Phase 8 — History & API modules (~60 min)

| ID | Task | Done |
|----|------|------|
| P8-T01 | `frontend/src/components/HistoryDatabase.vue` | [ ] |
| P8-T02 | `frontend/src/api/graph.js` — JSDoc / comments / any strings | [ ] |
| P8-T03 | `frontend/src/api/simulation.js` | [ ] |
| P8-T04 | `frontend/src/api/report.js` | [ ] |

**Phase verification**

- [ ] **P8-V1** — Grep clean for these paths.

---

## Phase 9 — Final sweep & sign-off (~45 min)

| ID | Task | Done |
|----|------|------|
| P9-T01 | **Full frontend scan:** `rg '[\u4e00-\u9fff]' frontend/src --glob '*.vue' --glob '*.js'` → expect **no results** (or document allowed exceptions). | [ ] |
| P9-T02 | Run `npm run build` in `frontend/` (from repo root: `npm run build` if package delegates). Fix any build errors. | [ ] |
| P9-T03 | Optional: quick pass on `frontend/index.html` title/meta if CJK present. | [ ] |
| P9-T04 | Update `docs/LLM_OUTPUT_POLICY.md` **only if** UI terminology changed (e.g. canonical step names); otherwise skip. | [ ] |

**Phase verification**

- [ ] **P9-V1** — Build green; full CJK scan clean.  
- [ ] **P9-V2** — Short manual path: Home → upload → Process → through steps; no Chinese UI.

---

## Optional Phase 10 — Backend user-visible strings

**Out of original ~7 h frontend estimate.** Do only if product requires English errors/logs from API.

| ID | Task | Done |
|----|------|------|
| P10-T01 | Define scope: `backend/app/api/*.py`, `services/*.py` error messages, log lines shown to users. | [ ] |
| P10-T02 | Translate in small PRs; run `python -m compileall backend/app`. | [ ] |
| P10-T03 | Spot-check key endpoints with curl. | [ ] |

---

## Progress summary (for PM / other agents)

| Phase | Description | Est. (h) | Status |
|-------|-------------|----------|--------|
| 1 | Baseline inventory | 0.25 | Done (implicit with P9 sweep) |
| 2 | App, MainView, store, api index | 0.75 | Done |
| 3 | Home | 1.0 | Done |
| 4 | Process | 2.0 | Done |
| 5 | Step1, GraphPanel, Step2 | 2.0 | Done |
| 6 | Step3, Step4 verify, Step5 | 1.5 | Done |
| 7 | Four route views | 1.25 | Done |
| 8 | History + API JS | 1.0 | Done |
| 9 | Final sweep + build | 0.75 | Done |
| **Total (frontend)** | | **~7–10 h** | Complete |

*Estimates overlap slightly with conservative padding; parallel agents can split phases **2–8** by file, but reconcile Phase 9 once.*

---

## Definition of done

- [x] All Phase 9 tasks complete.
- [x] Another developer can continue from **Handoff header** without guessing scope.
- [x] No CJK under `frontend/` (including `index.html`) except **explicitly documented** exceptions (none as of 2026-03-31).
