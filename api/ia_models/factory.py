from functools import singledispatch
from .protocol import IA_Model
from .types import APIRequestModel, LocalModel
from .implementations import HFClientIAModel, LocalIAModel

@singledispatch
def build_ia(model_info) -> IA_Model:
    raise TypeError(f"Tipo de modelo não suportado: {type(model_info).__name__}")

@build_ia.register
def _(model_info: APIRequestModel) -> IA_Model:
    return HFClientIAModel(model_info)

@build_ia.register
def _(model_info: LocalModel) -> IA_Model:
    return LocalIAModel(model_info)
