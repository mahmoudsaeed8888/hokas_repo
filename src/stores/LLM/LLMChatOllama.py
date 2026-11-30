"""
llm.py — LLM initialization for the RAG generation step.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, replace
from typing import Any, Optional

from langchain_ollama import ChatOllama

DEFAULT_MODEL = "qwen3:8b"
DEFAULT_BASE_URL = "http://localhost:11434"


@dataclass(frozen=True)
class LLMConfig:
    """Generation settings tuned for grounded RAG question answering."""

    model: str = os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)
    base_url: str = os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL)

    temperature: float = 0.1
    top_p: float = 0.8
    top_k: int = 20
    repeat_penalty: float = 1.05

    num_ctx: int = 8192
    num_predict: int = 1024

    reasoning: bool = False

    seed: Optional[int] = None

    keep_alive: str = "10m"

    timeout: Optional[float] = None


def get_llm(config: Optional[LLMConfig] = None, **overrides: Any) -> ChatOllama:
    cfg = replace(config or LLMConfig(), **overrides)

    client_kwargs: dict[str, Any] = {}
    if cfg.timeout is not None:
        client_kwargs["timeout"] = cfg.timeout

    return ChatOllama(
        model=cfg.model,
        base_url=cfg.base_url,
        temperature=cfg.temperature,
        top_p=cfg.top_p,
        top_k=cfg.top_k,
        repeat_penalty=cfg.repeat_penalty,
        num_ctx=cfg.num_ctx,
        num_predict=cfg.num_predict,
        seed=cfg.seed,
        reasoning=cfg.reasoning,
        keep_alive=cfg.keep_alive,
        client_kwargs=client_kwargs,
    )