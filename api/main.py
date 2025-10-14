import os
import sys
sys.path.append(os.path.dirname(__file__))

from pathlib import Path

# Adiciona o diretório raiz do projeto ao sys.path
project_root = Path(__file__).parent.parent  # ou Path.cwd() se estiver no notebook
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from flask import Flask, request, render_template, redirect, url_for, flash, session
from scripts.email_processor import EmailProcessor
from scripts.email_cassifier import EmailCassifier
from scripts.email_responder import EmailResponder
from scripts.email_info_factory import EmailInfo
from ia_models import build_ia, APIRequestModel, LocalModel, IA_Model
from dotenv import load_dotenv

import secrets

# Carrega variáveis do arquivo .env
load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = secrets.token_hex(16)

processor = EmailProcessor()
#Para usar o classificador local, descomente a linha abaixo
model_path = project_root / "models" / "email_classifier_pt.pkl"
responder = EmailResponder(provieder="fireworks-ai", api_key=os.environ.get("HF_TOKEN"))

inicial_model = "openai/gpt-oss-120b" 

# ---- Registry: cada entrada define as chaves necessárias e como criar a config ----
REGISTRY: list[tuple[set[str], callable]] = [
    # API/terceiros (HF): exige text + api_key + model (provider é opcional; default "hf")
    ({"api_key", "model"},
     lambda d: APIRequestModel(
         provider=d.get("provider", "hf"),
         api_key=d["api_key"],
         model=d["model"],
     )),
    # Local: exige text + model_path
    ({"model_path"},
     lambda d: LocalModel(model_path=d["model_path"])),
]

def pick_builder(body: dict):
    for required_keys, builder in REGISTRY:
        if required_keys.issubset(body.keys()):
            return builder
    raise ValueError("Formato de body não reconhecido pelos registradores.")

def get_request_form_fields(request):
    autor = request.form.get("autor")
    assunto = request.form.get("assunto")
    remetente = request.form.get("remetente")
    tipo = request.form.get("mensagemInput")
    
    return autor, assunto, remetente, tipo

def get_model_attr():
    return { "model_path": model_path }

@app.route("/")
def home():
    return redirect(url_for("formulario"))

@app.route("/email_form", methods=["GET", "POST"])
def formulario():
    if request.method == "POST":
        autor, assunto, remetente, tipo = get_request_form_fields(request)
        texto_pre_processado = None
        
        model_attrs = get_model_attr()

        if tipo == 'upload' and 'arquivo' in request.files:
            arquivo = request.files.get("arquivo")
            print(f"Arquivo: {arquivo}")
            texto_pre_processado = processor.pre_processar_upload(arquivo)
        elif tipo == 'message' and 'mensagem' in request.form:
            mensagem = request.form.get("mensagem")
            print(f"Mensagem: {mensagem}")
            texto_pre_processado = processor.pre_processar_texto(mensagem)
        else:
            raise Exception('Modo inconpativel:')
        
        builder = pick_builder(model_attrs)
        info = builder(model_attrs)
        
        categoria = None
        if texto_pre_processado:
            #categoria = responder.classificar(texto_pre_processado, inicial_model)
            # Para usar o classificador local, descomente a linha abaixo e comente a de cima
            categoria = EmailCassifier(info).classificar(texto_pre_processado)

        email_info = EmailInfo(
                autor=autor,
                remetente=remetente,
                assunto=assunto,
                corpo=texto_pre_processado
            ).format_info()
        
        #session['resposta_sugerida'] = responder.sugerir_resposta(email_info, categoria, inicial_model)
        session['resposta_sugerida'] = "resposta temporária"
        session['email_categoria'] = categoria
        
        return redirect(url_for("resposta"))
    

    return render_template("formulario.html")

@app.route("/email_answer")
def resposta():
    resposta =  session.get("resposta_sugerida", "Ainda não existe resposta.")
    categoria = session.get("email_categoria", "indefinida")
    
    return render_template("resposta.html", resposta=resposta, classificacao=categoria.capitalize())

if __name__ == '__main__':
    app.run(debug=True)
