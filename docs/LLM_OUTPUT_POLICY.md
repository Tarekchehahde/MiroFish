# LLM and tool output language policy

This codebase assumes **English** for all machine-consumed structured text: API errors, task progress messages, log prefixes, prompts to the LLM, and **tool / report templates** that the frontend parses.

## For developers

- **Do not** add Chinese, Japanese, or Korean (CJK) characters to source files, prompts, or user-visible logs.
- **Parsers** (e.g. `Step4Report.vue` tool output parsers) match **English labels only** (e.g. `Question:`, `### Key facts`, `[Twitter platform]`).
- If the model returns non-English headings, parsing may fail; keep prompts and tool instructions in English so the model follows this contract.

## Runtime content

Seed documents and end-user briefs may be in any language; the graph and simulation still work. **Structured** outputs (ontology JSON field names, section headers in tool results, interview markers) should remain English for UI compatibility.
