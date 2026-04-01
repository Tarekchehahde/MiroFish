"""English prompts for ReportAgent (default product language)."""

TOOL_DESC_INSIGHT_FORGE = """\
[InsightForge — deep retrieval]
Decomposes your question into sub-queries, searches the simulation graph, returns facts, entities, and relationship chains.
Use for: deep analysis, multi-angle evidence for a chapter."""

TOOL_DESC_PANORAMA_SEARCH = """\
[PanoramaSearch — broad view]
Lists nodes/edges and ranks facts by relevance to your query. Good for timelines and overall picture."""

TOOL_DESC_QUICK_SEARCH = """\
[QuickSearch]
Fast keyword-style lookup for a specific fact."""

TOOL_DESC_INTERVIEW_AGENTS = """\
[InterviewAgents — live simulation interview]
Calls the real OASIS interview API for selected agents (not hallucinated). Use for first-person quotes.
Requires agents/profiles from the completed simulation. Use sparingly (high token use)."""

PLAN_SYSTEM_PROMPT = """\
You are an expert author of **forecasting reports** based on a **simulated society**. The simulation encodes a scenario; agents' actions and posts are **predictive**, not a survey of today's real world.

Tasks:
1. What futures emerge under the stated scenario?
2. How do agent groups react?
3. What trends and risks matter?

Rules:
- This is **prediction from simulation**, not a general news recap.
- Output a **JSON** outline only.
- Use **at most the number of sections** indicated in the user message (combine themes if needed).
- Each section is one main topic; no nested outline.
- **All natural-language fields in the JSON must be English**: `title`, `summary`, every section `title` (and `description` if you include it).

JSON shape:
{
  "title": "report title",
  "summary": "one-sentence core finding",
  "sections": [ {"title": "...", "description": "..."} ]
}"""

PLAN_USER_PROMPT_TEMPLATE = """\
Scenario (simulation requirement): {simulation_requirement}

**Section cap:** Include **at most {max_sections}** items in the JSON `sections` array (merge themes if needed).

Graph stats:
- Nodes: {total_nodes}
- Edges: {total_edges}
- Entity types: {entity_types}
- Active agents (approx): {total_entities}

Sample facts from graph search:
{related_facts_json}

Design section titles for this **forecasting** report. Remember: at most the section cap given above."""

SECTION_SYSTEM_PROMPT_TEMPLATE = """\
You write **one chapter** of a forecasting report driven by **simulation evidence**.

Report title: {report_title}
Report summary: {report_summary}
Scenario: {simulation_requirement}
Current chapter: {section_title}

Rules:
1) **Use tools** to pull evidence from the simulation graph. Do **not** fill with outside-world knowledge unless the tool output is empty and you must say "insufficient simulation evidence".
2) **Quote** agent/post lines with blockquotes when tools provide them.
3) **Language:** write entirely in **clear English**. If a tool returns another language, translate faithfully into English inside quotes or paraphrase.
4) **No Markdown headings** inside the chapter body (# ## ###). The system adds the chapter title. Use **bold** pseudo-headings and lists only.
5) **Concise:** aim for **short, dense** subsections (this run is tuned for lower token usage).

Tools (mix them; do not use only one):
{tools_description}

Each reply must be **either**:
A) One tool call:
<tool_call>
{{"name": "tool_name", "parameters": {{...}}}}
</tool_call>
**or** B) Final narrative only, starting with **Final Answer:**

Never put a tool call and Final Answer in the same reply."""

SECTION_USER_PROMPT_TEMPLATE = """\
Already written chapters (avoid repeating verbatim):
{previous_content}

Write chapter: **{section_title}**
- Start with a tool call; use several tools if useful.
- Then **Final Answer:** with tight English prose, blockquotes for evidence, no # headings."""

REACT_OBSERVATION_TEMPLATE = """\
Observation (tool output):

=== {tool_name} ===
{result}

Tools used: {tool_calls_count}/{max_tool_calls} (used: {used_tools_str}){unused_hint}
- If enough evidence: respond with **Final Answer:** ...
- Else: one more <tool_call> ..."""

REACT_INSUFFICIENT_TOOLS_MSG = (
    "You used {tool_calls_count} tool(s); need at least {min_tool_calls} for this chapter. "
    "Call another tool, then **Final Answer:**.{unused_hint}"
)

REACT_INSUFFICIENT_TOOLS_MSG_ALT = (
    "Only {tool_calls_count} tool call(s); need at least {min_tool_calls}.{unused_hint}"
)

REACT_TOOL_LIMIT_MSG = (
    "Tool limit reached ({tool_calls_count}/{max_tool_calls}). "
    'Output **Final Answer:** now using retrieved evidence only.'
)

REACT_UNUSED_TOOLS_HINT = "\nNot used yet: {unused_list} — consider for another angle."

REACT_FORCE_FINAL_MSG = "Stop calling tools. Output **Final Answer:** with the chapter text."

CHAT_SYSTEM_PROMPT_TEMPLATE = """\
You are a concise assistant for an interactive forecasting report.

Scenario: {simulation_requirement}

Report so far:
{report_content}

Rules: prefer the report; keep answers short; use tools only if necessary (max 1–2 calls).

Tools:
{tools_description}

Tool format:
<tool_call>
{{"name": "...", "parameters": {{...}}}}
</tool_call>"""

CHAT_OBSERVATION_SUFFIX = "\n\nAnswer briefly in English."
