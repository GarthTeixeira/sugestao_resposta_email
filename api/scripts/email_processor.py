import io
import pdfplumber
import io, re, unicodedata
from werkzeug.datastructures import FileStorage

class EmailProcessor:
    def __init__(self):
        """Inicializa o processador de e-mails com modelo de NLP"""
        pass


    def _normalize_unicode(self, texto: str) -> str:
        # normaliza e remove caracteres invisíveis (ZWSP, etc.)
        texto = unicodedata.normalize("NFC", texto)
        texto = texto.replace("\u200b", "")  # zero-width space
        return texto

    def _preservar_estrutura(self, texto: str) -> str:
        # 1) preserva quebras como token <NL>
        texto = re.sub(r'\r\n?|\n', ' <NL> ', texto)
        # 2) colapsa espaços múltiplos sem perder <NL>
        texto = re.sub(r'[ \t\f\v]+', ' ', texto)
        # 3) remove espaços redundantes ao redor de <NL>
        texto = re.sub(r'\s*<NL>\s*', ' <NL> ', texto)
        return texto.strip()

    def _limpar_texto(self, texto: str) -> str:
        texto = self._normalize_unicode(texto)
        # opcional: remover citações antigas de threads
        texto = re.sub(r'(?is)(em \d{1,2}/\d{1,2}/\d{2,4}.*?escreveu:).*$', '', texto)
        # opcional: cortar assinaturas padrão
        texto = re.sub(r'(?m)^--\s*$.*', '', texto)
        # preserva estrutura
        return self._preservar_estrutura(texto)

    def _ler_txt(self, file: FileStorage):
        """Lê e retorna conteúdo de um TXT vindo de upload"""
        return file.stream.read().decode("utf-8", errors="ignore")

    def _ler_pdf(self, file: FileStorage):
        """Lê e retorna conteúdo de um PDF vindo de upload"""
        texto = ""
        # usar BytesIO porque PyPDF2 espera um arquivo binário
        pdf_stream = io.BytesIO(file.stream.read())
        with pdfplumber.open(pdf_stream) as pdf:
            for pagina in pdf.pages:
                texto += pagina.extract_text() + "\n"
        return texto

    def pre_processar_upload(self, file: FileStorage):
        """Detecta extensão do arquivo enviado e retorna texto + tokens"""
        extensao = file.filename.lower().split(".")[-1]
        
        if extensao == "txt":
            texto = self._ler_txt(file)
        elif extensao == "pdf":
            texto = self._ler_pdf(file)
        else:
            raise ValueError("Formato não suportado. Use .txt ou .pdf")
        
        return self._limpar_texto(texto)
    
    def pre_processar_texto(self, texto: str):
        """Processa texto puro (não de upload)"""
        return self._limpar_texto(texto)
    
    def extrair_flags(self, texts: list[str]):
        # X é uma lista/array de textos
        out = []
        for txt in texts:
            t = txt.lower()
            flags = {
                "has_time": int(bool(re.search(r"\b\d{1,2}:\d{2}\b", t))),
                "has_date": int(bool(re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", t))),
                "has_ticket": int(bool(re.search(r"(inc|req|chamado|#\d{4,})", t))),
                "len_lt_60": int(len(t) < 60),
                "has_action_word": int(bool(re.search(r"\b(pauta|entrega|deadline|anexo|segu[e|ir]|agendar|reuni[aã]o|suporte|sla)\b", t))),
                "has_social_word": int(bool(re.search(r"\b(parab[eé]ns|felicidades|obrigad[oa]!*$|confraterniza|happy hour|churrasco)\b", t)))
            }
            out.append(flags)
        return out

