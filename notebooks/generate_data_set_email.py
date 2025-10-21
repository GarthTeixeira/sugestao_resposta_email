import os, random, re
import pandas as pd
random.seed(42)


# 1) garantir diretório
os.makedirs("notebooks", exist_ok=True)

# 2) funções auxiliares para inserir sinais
def amostrar_hora():
    return random.choice([
        "14:00","09:30","16:15","10h","10h30","8:05"
    ])

def amostrar_data():
    return random.choice([
        "12/11/2025","05/10/2025","2025-10-20","31/12/25"
    ])

def amostrar_ticket():
    return random.choice([
        "#12345","INC456789","REQ98765"
    ])

def amostrar_emoji_social():
    return random.choice(["🎉","🥳","🍻","🙏","😊","👍","🙌"])

def com_ruido(txt):
    # injeta variações comuns: kkk, reticências, pontuação, casing
    v = [
        txt,
        txt + " " + amostrar_emoji_social(),
        txt.replace("á","a").replace("ã","a"),            # ruído de acento
        re.sub(r"\s+", " ", txt + " ..."),
        txt.capitalize(),
        txt.upper()
    ]
    return random.choice(v)

# 3) ampliar sobreposição de vocabulário e casos cinzas
produtivo_hard = [
    "Obrigado! Segue anexo o contrato e podemos falar às {hora}?",
    "Parabéns pelo avanço do projeto — precisamos fechar a pauta hoje às {hora}.",
    "Feliz {evento}! Precisamos confirmar o deploy até {data}.",
    "Valeu! Atualizei o ticket {ticket}. Pode validar ainda hoje?",
]

improdutivo_hard = [
    "Confraternização do time: reunião livre na sexta às {hora} 🍻",
    "Parabéns pelo trabalho! Sem pendências por agora.",
    "Obrigado pelo apoio! Nos vemos no coffee break às {hora}.",
    "Feliz {evento}! Só passando para desejar um ótimo dia " + amostrar_emoji_social(),
]

eventos = ["aniversário","fim de semana","natal","ano novo","projeto"]

# 4) ao gerar, injete sinais em parte dos exemplos
def gerar_produtivo():
    base = random.choice(produtivo_base + produtivo_base_extra + produtivo_hard)
    txt = base.format(
        acao=random.choice(produtivo_acao + produtivo_acao_extra),
        prazo=random.choice(produtivo_prazo + produtivo_prazo_extra),
        hora=amostrar_hora(),
        data=amostrar_data(),
        ticket=amostrar_ticket(),
        evento=random.choice(eventos)
    )
    # 40% dos casos com ruído
    if random.random() < 0.4:
        txt = com_ruido(txt)
    return txt

def gerar_improdutivo():
    bases = improdutivo_base + improdutivo_base_extra + improdutivo_hard
    base = random.choice(bases)
    
    if "{hora}" in base:
        txt = base.format(hora=amostrar_hora())
    else:
        if "{evento}" in base:
            txt = base.format(evento=random.choice(eventos))
        else:
            txt = base.format(acao=random.choice(improdutivo_acao + improdutivo_acao_extra))
        # injeta hora/data às vezes (confunde bem!)
        if random.random() < 0.35:
            txt += f" às {amostrar_hora()}"
    if random.random() < 0.2:
        txt += f" em {amostrar_data()}"
    if random.random() < 0.15:
        txt += f" (ref. {amostrar_ticket()})"
    # 40% de ruído
    if random.random() < 0.4:
        txt = com_ruido(txt)
    return txt

# Novos exemplos para emails produtivos
produtivo_base_extra = [
    "Gentileza {acao} conforme combinado",
    "Lembrete: {acao} precisa ser feito {prazo}",
    "Não esqueça de {acao} até {prazo}",
    "Favor priorizar {acao} para o projeto",
    "Atualize-nos sobre {acao} assim que possível",
    "Aguardamos {acao} para prosseguir",
    "Reforçando a necessidade de {acao} {prazo}",
    "Solicito urgência em {acao}",
    "Por gentileza, realize {acao} antes do prazo",
    "Informe o andamento de {acao} até {prazo}"
]
produtivo_acao_extra = [
    "preencher o formulário",
    "realizar o backup dos dados",
    "testar a nova funcionalidade",
    "enviar o orçamento",
    "finalizar a análise",
    "compartilhar o relatório",
    "atualizar o cadastro",
    "preparar a apresentação",
    "confirmar a entrega",
    "notificar o cliente"
]
produtivo_prazo_extra = [
    "o quanto antes",
    "até o início da tarde",
    "antes do fechamento",
    "até segunda-feira",
    "até o próximo encontro"
]

# Novos exemplos para emails improdutivos
improdutivo_base_extra = [
    "Espero que todos estejam bem!",
    "Desejo sucesso a todos!",
    "Aproveitem o {evento}!",
    "Que seja um excelente {evento}",
    "Muito obrigado pela atenção",
    "Fico feliz pelo {evento}",
    "Desejo um ótimo dia",
    "Agradeço pela parceria",
    "Tenham um excelente {evento}",
    "Feliz {evento} para todos!"
]
improdutivo_evento_extra = [
    "dia", "semana", "mês", "reunião", "descanso", "almoço", "coffee break"
]
improdutivo_acao_extra = [
    "participação", "dedicação", "atenção", "presença", "contribuição"
]

# Listas de exemplos para cada classe
produtivo_base = [
    "Preciso que você {acao} até {prazo}",
    "Favor {acao} para o cliente",
    "Solicito {acao} imediatamente",
    "Por favor, confirme {acao}",
    "Temos dúvidas sobre {acao}",
    "Necessário {acao} antes de {prazo}",
    "Pode verificar {acao}?",
    "Precisamos de {acao} para continuar",
    "Verifique o status de {acao}",
    "Envie {acao} até {prazo}"
]
produtivo_acao = [
    "atualizar o relatório",
    "resolver o chamado",
    "enviar os documentos pendentes",
    "confirmar a reunião",
    "revisar o contrato",
    "responder à solicitação do cliente",
    "validar os dados do sistema",
    "analisar a proposta",
    "fornecer feedback",
    "agendar reunião"
]
produtivo_prazo = [
    "hoje", "até sexta-feira", "até amanhã", "até o final do dia", "antes de quarta-feira"
]

improdutivo_base = [
    "Parabéns pelo {evento}!",
    "Obrigado por {acao}",
    "Desejo um ótimo {evento}",
    "Agradecemos {acao}",
    "Bom {evento} a todos!",
    "Feliz {evento}!",
    "Agradeço por {acao}",
    "Parabéns pelo excelente trabalho",
    "Obrigado pelo envio de {acao}",
    "Espero que tenha um ótimo {evento}"
]
improdutivo_evento = [
    "aniversário", "fim de semana", "início de semana", "trabalho", "projeto", "feriado", "natal", "ano novo"
]
improdutivo_acao = [
    "ajuda prestada", "colaboração", "compartilhamento dos materiais", "suporte"
]

# Combine all entries
produtivo_base += produtivo_base_extra
produtivo_acao += produtivo_acao_extra
produtivo_prazo += produtivo_prazo_extra

improdutivo_base += improdutivo_base_extra
improdutivo_evento += improdutivo_evento_extra
improdutivo_acao += improdutivo_acao_extra

# Gerar emails
emails, labels = [], []
for _ in range(1000):
    emails.append(gerar_produtivo()); labels.append("produtivo")
for _ in range(1000):
    emails.append(gerar_improdutivo()); labels.append("improdutivo")

# Criar DataFrame
df = pd.DataFrame({"email": emails, "label": labels})

# Embaralhar
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Salvar CSV
df.to_csv("notebooks/emails_produtivo_improdutivo.csv", index=False)

print("Dataset gerado com 200 emails e salvo em 'emails_produtivo_improdutivo.csv'")
print(df.head())
