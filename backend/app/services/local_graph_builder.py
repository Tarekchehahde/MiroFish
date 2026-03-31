"""
本地图谱构建：分块 + LLM 按本体抽取实体/关系，写入 JSON（替代 Zep GraphRAG）。
"""

from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List, Optional

from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from .graph_builder import GraphInfo
from . import local_graph_store as store

logger = get_logger("mirofish.local_graph")


def _merge_nodes(
    existing: List[Dict[str, Any]],
    new_items: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    by_key: Dict[str, Dict[str, Any]] = {}
    for n in existing:
        label = next((l for l in n.get("labels", []) if l not in ("Entity", "Node")), "")
        key = (n.get("name") or "").strip().lower() + "|" + label
        by_key[key] = n
    for raw in new_items:
        name = (raw.get("name") or "").strip()
        label = (raw.get("label") or raw.get("entity_type") or "").strip()
        if not name or not label:
            continue
        key = name.lower() + "|" + label
        summary = (raw.get("summary") or "").strip()
        attrs = raw.get("attributes") if isinstance(raw.get("attributes"), dict) else {}
        if key not in by_key:
            by_key[key] = {
                "uuid": str(uuid.uuid4()),
                "name": name,
                "labels": ["Entity", label],
                "summary": summary,
                "attributes": attrs,
            }
        else:
            cur = by_key[key]
            if summary and len(summary) > len(cur.get("summary") or ""):
                cur["summary"] = summary
            cur["attributes"] = {**cur.get("attributes", {}), **attrs}
    return list(by_key.values())


def _merge_edges(
    existing: List[Dict[str, Any]],
    new_items: List[Dict[str, Any]],
    name_to_uuid: Dict[str, str],
) -> List[Dict[str, Any]]:
    seen = {
        (e.get("source_node_uuid"), e.get("target_node_uuid"), e.get("name"), (e.get("fact") or "")[:120])
        for e in existing
    }
    out = list(existing)
    for raw in new_items:
        rel = (raw.get("relation") or raw.get("name") or "").strip()
        sn = (raw.get("source_name") or "").strip()
        tn = (raw.get("target_name") or "").strip()
        fact = (raw.get("fact") or "").strip()
        if not rel or not sn or not tn:
            continue
        su = name_to_uuid.get(sn.lower())
        tu = name_to_uuid.get(tn.lower())
        if not su or not tu:
            logger.debug(f"skip edge: unknown endpoint {sn} -> {tn}")
            continue
        tup = (su, tu, rel, fact[:120])
        if tup in seen:
            continue
        seen.add(tup)
        out.append({
            "uuid": str(uuid.uuid4()),
            "name": rel,
            "fact": fact or f"{sn} {rel} {tn}",
            "source_node_uuid": su,
            "target_node_uuid": tu,
            "attributes": {},
        })
    return out


def _name_uuid_map(nodes: List[Dict[str, Any]]) -> Dict[str, str]:
    m: Dict[str, str] = {}
    for n in nodes:
        name = (n.get("name") or "").strip().lower()
        if name and n.get("uuid"):
            m[name] = n["uuid"]
    return m


def _extract_batch(
    llm: LLMClient,
    ontology: Dict[str, Any],
    text: str,
) -> Dict[str, List]:
    entity_names = [e.get("name") for e in ontology.get("entity_types", []) if e.get("name")]
    edge_names = [e.get("name") for e in ontology.get("edge_types", []) if e.get("name")]
    system = (
        "You extract graph nodes and edges from text for social simulation. "
        "Output valid JSON only."
    )
    user = f"""Ontology — entity types (use exactly these labels for nodes): {entity_names}
Relationship types (use exactly these names for edges): {edge_names}

From the TEXT below, extract a JSON object with:
{{
  "nodes": [{{"name": string, "label": string, "summary": string, "attributes": object}}],
  "edges": [{{"source_name": string, "target_name": string, "relation": string, "fact": string}}]
}}

Rules:
- Every node "label" MUST be one of the entity types listed.
- Every edge "relation" MUST be one of the relationship types listed.
- Only include nodes/edges clearly supported by the TEXT.
- Keep summaries short (1-2 sentences).

TEXT:
{text}
"""
    try:
        data = llm.chat_json(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
            max_tokens=4096,
        )
    except Exception as e:
        logger.error(f"LLM extraction failed: {e}")
        return {"nodes": [], "edges": []}
    nodes = data.get("nodes") if isinstance(data.get("nodes"), list) else []
    edges = data.get("edges") if isinstance(data.get("edges"), list) else []
    return {"nodes": nodes, "edges": edges}


class LocalGraphBuilderService:
    """与 GraphBuilderService 对齐的本地实现（无 Zep）。"""

    def __init__(self, api_key: Optional[str] = None):
        self._llm = LLMClient()

    def create_graph(self, name: str) -> str:
        gid = store.new_graph_id()
        state = {
            "graph_id": gid,
            "name": name,
            "ontology": {},
            "nodes": [],
            "edges": [],
            "simulation_memory": [],
        }
        store.save(state)
        return gid

    def set_ontology(self, graph_id: str, ontology: Dict[str, Any]):
        state = store.load(graph_id)
        if not state:
            raise ValueError(f"local graph not found: {graph_id}")
        state["ontology"] = ontology
        store.save(state)

    def add_text_batches(
        self,
        graph_id: str,
        chunks: List[str],
        batch_size: int = 3,
        progress_callback: Optional[Callable] = None,
    ) -> List[str]:
        state = store.load(graph_id)
        if not state:
            raise ValueError(f"local graph not found: {graph_id}")
        ontology = state.get("ontology") or {}
        total = len(chunks)
        fake_uuids: List[str] = []
        for i in range(0, total, batch_size):
            batch = chunks[i : i + batch_size]
            batch_num = i // batch_size + 1
            n_batches = (total + batch_size - 1) // batch_size
            if progress_callback:
                progress_callback(
                    f"本地 LLM 抽取 batch {batch_num}/{n_batches} ({len(batch)} 块)...",
                    min(1.0, (i + len(batch)) / total),
                )
            combined = "\n\n".join(batch)
            extracted = _extract_batch(self._llm, ontology, combined)
            nodes = state.get("nodes") or []
            edges = state.get("edges") or []
            nodes = _merge_nodes(nodes, extracted.get("nodes") or [])
            edges = _merge_edges(edges, extracted.get("edges") or [], _name_uuid_map(nodes))
            state["nodes"] = nodes
            state["edges"] = edges
            store.save(state)
            fake_uuids.append(str(uuid.uuid4()))
        return fake_uuids

    def _wait_for_episodes(
        self,
        episode_uuids: List[str],
        progress_callback: Optional[Callable] = None,
        timeout: int = 600,
    ):
        if progress_callback:
            progress_callback("本地模式：无需等待外部图谱服务", 1.0)

    def _get_graph_info(self, graph_id: str) -> GraphInfo:
        state = store.load(graph_id)
        if not state:
            raise ValueError(f"local graph not found: {graph_id}")
        nodes = state.get("nodes") or []
        edges = state.get("edges") or []
        entity_types: set = set()
        for n in nodes:
            for lab in n.get("labels") or []:
                if lab not in ("Entity", "Node"):
                    entity_types.add(lab)
        return GraphInfo(
            graph_id=graph_id,
            node_count=len(nodes),
            edge_count=len(edges),
            entity_types=list(entity_types),
        )

    def get_graph_data(self, graph_id: str) -> Dict[str, Any]:
        state = store.load(graph_id)
        if not state:
            raise ValueError(f"local graph not found: {graph_id}")
        node_map = {n["uuid"]: n.get("name") or "" for n in state.get("nodes") or []}
        nodes_data = []
        for node in state.get("nodes") or []:
            nodes_data.append({
                "uuid": node.get("uuid"),
                "name": node.get("name"),
                "labels": node.get("labels") or [],
                "summary": node.get("summary") or "",
                "attributes": node.get("attributes") or {},
                "created_at": None,
            })
        edges_data = []
        for edge in state.get("edges") or []:
            edges_data.append({
                "uuid": edge.get("uuid"),
                "name": edge.get("name") or "",
                "fact": edge.get("fact") or "",
                "fact_type": edge.get("name") or "",
                "source_node_uuid": edge.get("source_node_uuid"),
                "target_node_uuid": edge.get("target_node_uuid"),
                "source_node_name": node_map.get(edge.get("source_node_uuid"), ""),
                "target_node_name": node_map.get(edge.get("target_node_uuid"), ""),
                "attributes": edge.get("attributes") or {},
                "created_at": None,
                "valid_at": None,
                "invalid_at": None,
                "expired_at": None,
                "episodes": [],
            })
        return {
            "graph_id": graph_id,
            "nodes": nodes_data,
            "edges": edges_data,
            "node_count": len(nodes_data),
            "edge_count": len(edges_data),
        }

    def delete_graph(self, graph_id: str):
        store.delete_graph(graph_id)
