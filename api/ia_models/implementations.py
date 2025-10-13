from __future__ import annotations
from .protocol import IA_Model
from .types import APIRequestModel, LocalModel
from typing import TYPE_CHECKING

# Evita importar libs pesadas em import-time para quem só usa Local
if TYPE_CHECKING:
    from huggingface_hub import InferenceClient  # type: ignore

import pickle

class LocalIAModel:
    def __init__(self, info: LocalModel):
        self._path = info.model_path
        # Carrega uma vez só (evita custo por chamada)
        with open(self._path, "rb") as f:
            self._model = pickle.load(f)

    def generate(self, prompt: str) -> str:
        # seu modelo local deve ter .predict; ajuste conforme necessário
        fragments = prompt.split('.')
        return self._model.predict(fragments)

class HFClientIAModel:
    def __init__(self, info: APIRequestModel):
        # import tardio: só carrega se realmente usar API
        from huggingface_hub import InferenceClient
        # A API real usa (model=..., token=...), ajuste conforme seu client
        self._client = InferenceClient(model=info.model, token=info.api_key)
        self._model  = info.model
        self._provider = info.provider

    def generate(self, prompt: str, payload: dict | None = None) -> str:
        if payload is None:
            payload = {
                "model": self._model,
                "messages": [{"role": "user", "content": prompt}],
            }
        completion = self._client.chat.completions.create(**payload)
        if not completion or not getattr(completion, "choices", None):
            raise ValueError("Nenhuma resposta gerada pela API.")
        return completion.choices[0].message.content
