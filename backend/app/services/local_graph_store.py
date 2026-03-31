"""
本地图谱持久化（无 Zep）：JSON 文件 + LLM 抽取。
"""

from __future__ import annotations

import json
import os
import uuid
from typing import Any, Dict, List, Optional

from ..config import Config


def _store_dir() -> str:
    d = os.path.join(Config.UPLOAD_FOLDER, "local_graphs")
    os.makedirs(d, exist_ok=True)
    return d


def graph_path(graph_id: str) -> str:
    safe = graph_id.replace("/", "_").replace("..", "")
    return os.path.join(_store_dir(), f"{safe}.json")


def load(graph_id: str) -> Optional[Dict[str, Any]]:
    path = graph_path(graph_id)
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(state: Dict[str, Any]) -> None:
    gid = state.get("graph_id")
    if not gid:
        raise ValueError("state missing graph_id")
    path = graph_path(gid)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def append_simulation_memory(graph_id: str, text: str) -> None:
    state = load(graph_id)
    if not state:
        state = {
            "graph_id": graph_id,
            "name": "",
            "ontology": {},
            "nodes": [],
            "edges": [],
            "simulation_memory": [],
        }
    mem = state.setdefault("simulation_memory", [])
    mem.append(text)
    save(state)


def delete_graph(graph_id: str) -> None:
    path = graph_path(graph_id)
    if os.path.isfile(path):
        os.remove(path)


def new_graph_id() -> str:
    return f"mirofish_{uuid.uuid4().hex[:16]}"


def nodes_as_dicts(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    return list(state.get("nodes") or [])


def edges_as_dicts(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    return list(state.get("edges") or [])


def simulation_memory_text(state: Dict[str, Any]) -> str:
    lines = state.get("simulation_memory") or []
    return "\n".join(lines) if lines else ""
