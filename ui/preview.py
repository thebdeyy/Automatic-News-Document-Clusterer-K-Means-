"""Clearly labelled prototype data used only when Design preview is enabled."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample-preview.json"
PREVIEW_LABEL = "Design preview with sample data"


@lru_cache(maxsize=1)
def _data() -> dict[str, Any]:
    return json.loads(_DATA_PATH.read_text(encoding="utf-8"))


CLUSTER_NAMES = tuple(item["name"] for item in _data()["clusters"])
CATEGORIES = tuple(_data()["categories"])
MATRIX = tuple(tuple(row) for row in _data()["matrix"])
CLUSTER_KEYWORDS = tuple(
    tuple((str(word), float(weight)) for word, weight in cluster["keywords"])
    for cluster in _data()["clusters"]
)
SOURCE_NAME = "news_sample.csv and headlines.txt"


def documents() -> list[dict[str, Any]]:
    """Return copies of the design prototype records in app document shape."""
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "content": row["text"],
            "category": row["category"],
            "source": row["source"],
            "x": row["x"],
            "y": row["y"],
            "distance": row["dist"],
            "cluster": row["cluster"],
        }
        for row in _data()["docs"]
    ]


def history() -> list[dict[str, Any]]:
    """Return the sample K-Means iteration frames for chart prototypes."""
    return list(_data()["trace"])


def cluster_sizes() -> list[int]:
    return [int(cluster["size"]) for cluster in _data()["clusters"]]


def summary() -> dict[str, Any]:
    rows = documents()
    return {
        "documents": len(rows),
        "files": len({row["source"] for row in rows}),
        "clusters": len(CLUSTER_NAMES),
        "latest_k": len(CLUSTER_NAMES),
        "purity": float(_data()["purity"]),
        "rand": float(_data()["rand"]),
        "initialization": "Furthest-Document",
    }


def experiment_history() -> list[dict[str, Any]]:
    """Return the three approved illustrative rows from the design prototype."""
    final_sse = float(history()[-1]["sse"])
    return [
        {"run": "Run 3", "k": 4, "initialization": "Furthest-Document", "iterations": len(history()), "sse": final_sse},
        {"run": "Run 2", "k": 4, "initialization": "Random", "iterations": 9, "sse": round(final_sse * 1.18, 1)},
        {"run": "Run 1", "k": 3, "initialization": "Random", "iterations": 7, "sse": round(final_sse * 1.71, 1)},
    ]
