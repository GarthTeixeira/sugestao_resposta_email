import numpy
from collections import Counter
from ia_models import IA_Model, build_ia, APIRequestModel, LocalModel
class EmailCassifier:
    def __init__(self, model: APIRequestModel | LocalModel = None):
        """Inicializa o classificador de e-mails com modelo pré-treinado"""
        self.__ia_model: IA_Model = build_ia(model)

    def classificar(self, email_texto):
        """Classifica o e-mail com base nos tokens pré-processados"""
        # Aqui assumimos que o modelo espera uma lista de tokens
        if not self.classificar_por_tamanho_texto(email_texto):
            return "improdutivo"
        
        return self.classificar_por_conteudo_texto(email_texto)
    
    def classificar_por_tamanho_texto(self, email_text, max_length=10000):
        """Valida se o texto do e-mail não excede o tamanho máximo"""
        return False if len(email_text) > max_length else True 
    
    def classificar_por_conteudo_texto(self, email_text:str):
        """Quebra email em fragmentos e classifica cada um"""
        resposta_gerada = self.__ia_model.generate(email_text)
        print(f"Resposta gerada pelo modelo: {resposta_gerada}")
        if isinstance(resposta_gerada, numpy.ndarray):
            contador = Counter(resposta_gerada)
            resposta_gerada = contador.most_common(1)[0][0] 
        return resposta_gerada
        
        
       