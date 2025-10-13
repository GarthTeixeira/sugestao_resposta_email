from typing import Protocol, runtime_checkable

@runtime_checkable
class IA_Model(Protocol):
    def generate(self, prompt: str) -> str: ...
