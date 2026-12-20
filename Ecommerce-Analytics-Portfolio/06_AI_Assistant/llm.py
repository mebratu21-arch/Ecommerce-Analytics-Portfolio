"""
GlobalShop Online — Multi-Provider LLM Client
File: 06_AI_Assistant/llm.py

Supports:
  1. OpenAI API (`OPENAI_API_KEY`)
  2. Local Ollama / OpenAI-compatible server (`OLLAMA_BASE_URL`, e.g. llama3.1:8b)
  3. Deterministic offline fallback (zero API keys, zero network required!)
"""

from __future__ import annotations

import os
from typing import Optional

from config import SETTINGS


class LLMClient:
    def __init__(self, provider: str | None = None) -> None:
        self.requested_provider = (provider or SETTINGS.llm_provider).lower()
        self.active_provider = "offline"
        self.model = "offline-deterministic"
        self._client = None
        self._init_client()

    def _init_client(self) -> None:
        if self.requested_provider == "offline":
            return

        # Try OpenAI first if configured
        api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
        if self.requested_provider in ("auto", "openai") and api_key:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=api_key, timeout=10.0)
                self.active_provider = "openai"
                self.model = SETTINGS.openai_model
                return
            except Exception:
                self._client = None

        # Try local Ollama (OpenAI-compatible endpoint) only if explicitly requested
        if self.requested_provider == "ollama":
            try:
                from openai import OpenAI

                self._client = OpenAI(
                    base_url=SETTINGS.ollama_base_url,
                    api_key="ollama",
                    timeout=15.0,
                )
                self.active_provider = "ollama"
                self.model = SETTINGS.ollama_model
            except Exception:
                self._client = None

    @property
    def is_live(self) -> bool:
        return self._client is not None

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        if not self._client:
            raise RuntimeError("No live LLM provider active.")
        resp = self._client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return (resp.choices[0].message.content or "").strip()

    def fallback_to_offline(self) -> None:
        self._client = None
        self.active_provider = "offline"
        self.model = "offline-deterministic"
