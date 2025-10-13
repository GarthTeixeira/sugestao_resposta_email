from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class APIRequestModel:
    provider: str
    api_key: str
    model: str
    def __post_init__(self):
        if not self.provider: raise ValueError("Sem provedor especificado.")
        if not self.api_key:  raise ValueError("Sem chave de API especificada.")
        if not self.model:    raise ValueError("Sem modelo especificado.")

@dataclass(frozen=True)
class LocalModel:
    model_path: str
    def __post_init__(self):
        if not self.model_path:
            raise ValueError("Sem caminho do modelo especificado.")
