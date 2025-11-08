import pandas as pd, numpy as np, re, random

random.seed(42)
np.random.seed(42)

df = pd.read_csv("notebooks/emails_produtivo_improdutivo.csv")

def amostra_hora():
    return random.choice(["09:30","10h","10h30","14:00","16:15","8:05"])

def amostra_data():
    return random.choice(["12/11/2025","05/10/2025","2025-10-20","31/12/25"])

def amostra_ticket():
    return random.choice(["#12345","INC456789","REQ98765"])

social_terms = ["parabéns","felicidades","happy hour","confraternização","🍻","🎉","🙏","😊"]
acao_terms   = ["pauta","reunião","agendar","entrega","deadline","anexo","segue","suporte","SLA","ticket"]

def injeta_sinais(txt, label):
    t = str(txt)
    # probabilidades diferentes por classe
    if label == "produtivo":
        if random.random() < 0.35: t += f" às {amostra_hora()}"
        if random.random() < 0.25: t += f" {amostra_data()}"
        if random.random() < 0.20: t += f" ref. {amostra_ticket()}"
        if random.random() < 0.60: t += f" {random.choice(acao_terms)}"
        if random.random() < 0.15: t += f" {random.choice(social_terms)}"
        if random.random() < 0.30 and len(t) < 60: t += " detalhar pontos e próximos passos"
    else:  # improdutivo
        if random.random() < 0.15: t += f" às {amostra_hora()}"
        if random.random() < 0.08: t += f" {amostra_data()}"
        if random.random() < 0.05: t += f" ref. {amostra_ticket()}"
        if random.random() < 0.30: t += f" {random.choice(social_terms)}"
        if random.random() < 0.15: t += f" {random.choice(acao_terms)}"
        # mantenha maioria curta, mas alongue alguns para quebrar o viés
        if random.random() < 0.25 and len(t) < 60:
            t += " (apenas para avisar, sem necessidade de ação)"
    return t

# cria uma cópia aumentada (ex.: duplica 1x; ajuste o fator conforme quiser)
aug = df.copy()
aug["email"] = aug.apply(lambda r: injeta_sinais(r["email"], r["label"]), axis=1)

# opcional: concatena original + aumentado (ou substitua)
df_aug = pd.concat([df, aug], ignore_index=True)
df_aug = df_aug.sample(frac=1.0, random_state=42).reset_index(drop=True)

df_aug.to_csv("notebooks/emails_produtivo_improdutivo_aug.csv", index=False)
print("OK: notebooks/emails_produtivo_improdutivo_aug.csv gerado")
