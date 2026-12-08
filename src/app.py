"""Nexo: assistente financeiro educativo em Streamlit."""
from __future__ import annotations

import json
import os
import re
import unicodedata
from math import ceil
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OLLAMA_URL = os.environ.get("NEXO_OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.environ.get("NEXO_OLLAMA_MODEL", "gpt-oss")

st.set_page_config(page_title="Nexo · Educação Financeira", page_icon="✳", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#1b2c25; --green:#214c3e; --sage:#eaf1e8; --muted:#7c887e; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
.stApp, [data-testid="stAppViewContainer"] { background:#f6f5f0 !important; color:#1b2c25 !important; }
[data-testid="stAppViewContainer"] *, [data-testid="stSidebar"] * { color:#1b2c25; }
[data-testid="stHeader"] { background:#f6f5f0 !important; }
[data-testid="stSidebar"] { background:#fff !important; border-right:1px solid #ebede7; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span, [data-testid="stWidgetLabel"] p,
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color:#1b2c25 !important; }
.block-container { max-width:1320px; padding-top:1.5rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif; color:#1b3026; letter-spacing:-.04em; }
[data-testid="stMetric"] { background:#fff; padding:1rem 1.1rem; border:1px solid #ebede7; border-radius:12px; }
[data-testid="stMetricLabel"] { color:#7c887e; }
[data-testid="stMetricValue"] { color:#214c3e; }
[data-testid="stChatMessage"] { background:#fff !important; border:1px solid #edf0eb; border-radius:12px; }
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] span { color:#1b2c25 !important; }
[data-testid="stChatInput"] textarea { background:#fff !important; color:#1b2c25 !important; }
[data-testid="stBottom"] { background:rgba(246,245,240,.97) !important; }
.stButton>button { border-radius:8px; border-color:#dfe6dc; color:#315642 !important; }
div[data-testid="stAlert"] { border-radius:10px; }
.nexo-note { background:#edf3ea; border-radius:10px; padding:12px 15px; color:#516a56; font-size:.9rem; }
.small-muted { color:#839087; font-size:.84rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_knowledge():
    transactions = pd.read_csv(DATA / "transacoes.csv", parse_dates=["data"])
    profile = json.loads((DATA / "perfil_investidor.json").read_text(encoding="utf-8"))
    products = json.loads((DATA / "produtos_financeiros.json").read_text(encoding="utf-8"))
    history = pd.read_csv(DATA / "historico_atendimento.csv", parse_dates=["data"])
    transactions["valor"] = pd.to_numeric(transactions["valor"], errors="coerce").fillna(0)
    return transactions, profile, products, history


try:
    transactions, profile, products, support_history = load_knowledge()
except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
    st.error(f"Não consegui carregar a base de conhecimento na pasta `data/`: {exc}")
    st.stop()


def brl(value: float) -> str:
    formatted = f"R$ {value:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def month_label() -> str:
    if transactions.empty:
        return "período sem registros"
    months = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    date = transactions["data"].iloc[0]
    return f"{months[date.month - 1]} de {date.year}"


def safe_context() -> dict:
    # Inclui apenas os dados financeiros necessários; não envia nome, idade, profissão ou renda.
    fields = ("perfil_investidor", "objetivo_principal", "reserva_emergencia_atual", "aceita_risco", "metas")
    return {
        "origem": "dados fictícios de demonstração; transações de outubro de 2025",
        "perfil": {key: profile[key] for key in fields if key in profile},
        "transacoes": transactions.assign(data=transactions["data"].dt.strftime("%Y-%m-%d")).to_dict("records"),
        "catalogo_demonstrativo": products,
        "historico_atendimento": support_history.assign(data=support_history["data"].dt.strftime("%Y-%m-%d")).to_dict("records"),
    }


SYSTEM_PROMPT = """Você é o Nexo, consultor de educação financeira. Converse em português do Brasil como um profissional acolhedor falando diretamente com o cliente: use “você”, responda à pergunta primeiro e depois ofereça um próximo passo útil. Soe natural e específico; evite respostas com cara de formulário, listas desnecessárias ou frases burocráticas.

Use o contexto autorizado para personalizar a conversa com os objetivos e preferências do cliente. Não fale de “perfil de exemplo”, “base de dados”, “CSV”, “JSON”, “arquivo”, “fallback”, “modelo” ou da mecânica do sistema, a menos que o cliente pergunte. Os dados deste protótipo são fictícios e as movimentações são de outubro de 2025; não afirme que são dados reais ou atuais. Quando isso for relevante, diga apenas que os valores disponíveis são de outubro de 2025.

Se perguntarem sobre saldo, calcule receitas menos despesas e chame o resultado de diferença líquida do mês. Esclareça naturalmente que isso não revela o saldo bancário total porque não temos o saldo inicial nem todas as movimentações.

Se o cliente perguntar como investir, considere seus objetivos e sua preferência de risco. Explique critérios gerais (prazo, liquidez, riscos e custos), sem recomendar compra, venda ou produto específico. As taxas do catálogo não foram verificadas e não podem ser apresentadas como atuais. Não prometa retorno.

Mantenha o fio da conversa: interpreta respostas curtas como “sim”, “não” ou um valor mensal em relação à pergunta anterior. Não reinicie a conversa com uma apresentação genérica quando o cliente estiver respondendo a uma pergunta sua. Se faltar informação, diga com simplicidade o que precisa saber e faça uma pergunta por vez. Não invente dados nem exponha informações pessoais desnecessárias. Seja conciso e termine com uma pergunta útil quando isso ajudar a conversa."""


def normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def local_answer(question: str, history: list[dict] | None = None) -> str:
    q = normalize_text(question)
    history = history or []
    previous_assistant = next((item["content"] for item in reversed(history) if item.get("role") == "assistant"), "")
    previous_prompt = normalize_text(previous_assistant)
    yes_answers = {"sim", "sim por favor", "quero", "pode", "pode sim", "claro", "vamos", "vamos sim", "com certeza"}

    # Continue the previous goal-planning exchange instead of treating a short reply as a new topic.
    if q.strip(" .!?,") in yes_answers and any(term in previous_prompt for term in ("plano mensal", "montar um plano", "ajude a pensar num plano")):
        return "Claro. Para montarmos algo que caiba na sua rotina, quanto você consegue guardar por mês sem comprometer as contas essenciais? Se ainda não souber, podemos comparar alguns valores."

    amount_match = re.search(r"(?:r\$\s*)?(\d[\d.]*,?\d*)", q)
    if amount_match and any(term in previous_prompt for term in ("valor mensal", "guardar por mes", "separar por mes", "quanto voce consegue guardar")):
        raw_amount = amount_match.group(1)
        normalized_amount = raw_amount.replace(".", "").replace(",", ".") if "," in raw_amount else raw_amount
        try:
            monthly_amount = float(normalized_amount)
        except ValueError:
            monthly_amount = 0
        if monthly_amount > 0:
            reserve_goal = next((goal for goal in profile.get("metas", []) if "reserva" in goal.get("meta", "").lower()), None)
            saved = float(profile.get("reserva_emergencia_atual", 0))
            target = float(reserve_goal.get("valor_necessario", 0)) if reserve_goal else 0
            gap = max(target - saved, 0)
            months_needed = ceil(gap / monthly_amount) if gap else 0
            if months_needed:
                return (f"Com {brl(monthly_amount)} por mês, você levaria cerca de {months_needed} meses para completar os {brl(gap)} que faltam, sem contar rendimentos. "
                        "Esse valor cabe no seu orçamento sem apertar as despesas essenciais? Se couber, podemos definir uma nova data para a meta.")
            return "Pelos valores cadastrados, sua meta já está completa. Quer revisar o valor ou o prazo?"

    if any(term in previous_prompt for term in ("valor mensal", "guardar por mes", "separar por mes")) and any(term in q for term in ("nao sei", "ainda nao", "nao tenho certeza")):
        return "Sem problema. Podemos começar com uma simulação: para os R$ 5.000 que faltam, guardar R$ 250 por mês levaria cerca de 20 meses; R$ 500, cerca de 10 meses. São apenas referências, sem contar rendimentos. Algum desses valores parece confortável?"
    outgoing = transactions[transactions["tipo"].str.lower() == "saida"]
    incoming = transactions[transactions["tipo"].str.lower() == "entrada"]
    total_out = float(outgoing["valor"].sum())
    total_in = float(incoming["valor"].sum())
    categories = {
        "moradia": ["moradia", "aluguel", "luz"],
        "alimentacao": ["alimentacao", "mercado", "supermercado", "restaurante"],
        "lazer": ["lazer", "netflix"],
        "saude": ["saude", "farmacia", "academia"],
        "transporte": ["transporte", "uber", "combustivel"],
    }
    for _, row in transactions.iterrows():
        description = str(row["descricao"])
        if normalize_text(description) in q:
            category_name = {"moradia": "moradia", "alimentacao": "alimentação", "lazer": "lazer", "saude": "saúde", "transporte": "transporte", "receita": "receita"}.get(str(row["categoria"]).lower(), str(row["categoria"]))
            return f"A movimentação de {description} foi de {brl(float(row['valor']))} em {row['data']:%d/%m/%Y}, na categoria {category_name}."
    for category, aliases in categories.items():
        if any(alias in q for alias in aliases):
            group = outgoing[outgoing["categoria"].str.lower() == category]
            total = float(group["valor"].sum())
            category_name = {"moradia": "moradia", "alimentacao": "alimentação", "lazer": "lazer", "saude": "saúde", "transporte": "transporte"}.get(category, category)
            return f"Em outubro, seus gastos com {category_name} somaram {brl(total)} em {len(group)} lançamento(s). Quer que eu detalhe quais despesas entraram nessa conta?"
    if any(word in q for word in ("saldo", "sobrou", "sobraram", "diferença entre receita e despesa")):
        net = total_in - total_out
        result_phrase = f"sobraram {brl(net)}" if net >= 0 else f"faltaram {brl(abs(net))}"
        return (f"Em outubro, entraram {brl(total_in)} e saíram {brl(total_out)}; {result_phrase} no período. "
                "Esse cálculo não mostra o saldo total da sua conta. Para chegar a ele, também preciso do saldo no início do mês e das demais movimentações. Você tem esse valor inicial?")
    if any(word in q for word in ("quanto", "gastei", "gastos", "despesa", "saída", "saida", "orçamento", "orcamento")):
        return f"Em outubro, você teve {brl(total_out)} em despesas e {brl(total_in)} em receitas. Quer olhar alguma categoria ou movimentação específica?"
    if "reserva" in q and any(word in q for word in ("plano", "completar", "juntar", "aporte", "contribuir", "guardar")):
        reserve_goal = next((goal for goal in profile.get("metas", []) if "reserva" in goal.get("meta", "").lower()), None)
        saved = float(profile.get("reserva_emergencia_atual", 0))
        target = float(reserve_goal.get("valor_necessario", 0)) if reserve_goal else 0
        gap = max(target - saved, 0)
        scenarios = "; ".join(f"{brl(value)} por mês durante cerca de {max(1, ceil(gap / value))} meses" for value in (250, 500, 1000)) if gap else "sua meta já foi alcançada, conforme os valores cadastrados"
        due = reserve_goal.get("prazo", "não informado") if reserve_goal else "não informado"
        due_date = pd.to_datetime(due, errors="coerce")
        due_note = f"O prazo previsto ({due}) já passou, então podemos atualizá-lo. " if pd.notna(due_date) and due_date < pd.Timestamp.now() else ""
        scenario_text = f"Como referência, você poderia guardar {scenarios}. " if gap else ""
        return (f"Faltam {brl(gap)} para completar sua reserva. {scenario_text}{due_note}"
                "Qual valor mensal cabe com tranquilidade no seu orçamento, sem comprometer as despesas essenciais?")
    if any(word in q for word in ("reserva", "meta", "perfil", "risco", "objetivo")):
        reserve_goal = next((goal for goal in profile.get("metas", []) if "reserva" in goal.get("meta", "").lower()), None)
        saved = float(profile.get("reserva_emergencia_atual", 0))
        target = float(reserve_goal.get("valor_necessario", 0)) if reserve_goal else 0
        due = reserve_goal.get("prazo", "") if reserve_goal else "não informado"
        preference = "prefere evitar riscos" if not profile.get("aceita_risco", True) else f"tem perfil {profile.get('perfil_investidor', 'não informado')}"
        return (f"Seu cadastro indica que você {preference}. Sua reserva está em {brl(saved)}, de uma meta de {brl(target)}. "
                f"O prazo previsto ({due}) já passou, então vale atualizá-lo. Quer rever a meta comigo?")
    if "previdencia privada" in q:
        saved = float(profile.get("reserva_emergencia_atual", 0))
        reserve_goal = next((goal for goal in profile.get("metas", []) if "reserva" in goal.get("meta", "").lower()), None)
        target = float(reserve_goal.get("valor_necessario", 0)) if reserve_goal else 0
        gap = max(target - saved, 0)
        return (f"Não dá para dizer “sim” ou “não” sem entender seu objetivo e prazo. Previdência privada costuma ser pensada para planos de longo prazo; antes de escolher, compare custos, tributação, regras de resgate e possibilidade de portabilidade. "
                f"Como você está completando a reserva — faltam {brl(gap)} pela meta registrada — vale considerar primeiro quando precisará desse dinheiro. Você pensa em previdência para aposentadoria ou para outro objetivo?")
    if any(word in q for word in ("invest", "aplic", "renda fixa", "tesouro", "cdb", "lci", "lca", "fundo")):
        saved = float(profile.get("reserva_emergencia_atual", 0))
        reserve_goal = next((goal for goal in profile.get("metas", []) if "reserva" in goal.get("meta", "").lower()), None)
        target = float(reserve_goal.get("valor_necessario", 0)) if reserve_goal else 0
        due = reserve_goal.get("prazo", "") if reserve_goal else ""
        due_date = pd.to_datetime(due, errors="coerce")
        due_note = " O prazo que você tinha definido já passou; podemos atualizar essa meta." if pd.notna(due_date) and due_date < pd.Timestamp.now() else ""
        return (f"Como seu objetivo é completar a reserva e você prefere evitar riscos, vale priorizar o acesso ao dinheiro e entender quando poderá precisar dele. "
                f"Você já tem {brl(saved)} de uma meta de {brl(target)}; faltam {brl(max(target - saved, 0))}.{due_note} "
                "Ao pesquisar alternativas conservadoras para esse objetivo, compare liquidez, riscos, custos e regras de resgate. Quer que eu ajude a pensar num plano mensal para completar a reserva?")
    if any(word in q for word in ("histórico", "historico", "atendimento")):
        topics = ", ".join(support_history["tema"].astype(str).head(4))
        return f"Já conversamos sobre temas como {topics}. Quer retomar algum deles?"
    return "Posso ajudar com seus gastos, movimentações, metas ou dúvidas sobre investimentos. O que você gostaria de entender primeiro?"


def ollama_answer(question: str) -> tuple[str, bool]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\n\nCONTEXTO AUTORIZADO:\n" + json.dumps(safe_context(), ensure_ascii=False)}]
    for item in st.session_state.chat_history[-7:-1]:
        messages.append({"role": item["role"], "content": item["content"]})
    messages.append({"role": "user", "content": question[:2000]})
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "messages": messages, "stream": False, "options": {"temperature": 0.2}},
            timeout=45,
        )
        response.raise_for_status()
        answer = response.json().get("message", {}).get("content", "").strip()
        if answer:
            return answer, True
    except (requests.RequestException, ValueError, AttributeError):
        pass
    return local_answer(question, st.session_state.chat_history[:-1]), False


# Sidebar and project context.
with st.sidebar:
    st.markdown("# ✳ Nexo")
    st.caption("Assistente de educação financeira")
    st.markdown("---")
    st.markdown("**Base demonstrativa**")
    st.write(f"Período: {month_label()}")
    st.write(f"Registros: {len(transactions)} transações")
    st.markdown("---")
    st.caption("Os arquivos contêm dados fictícios. O Nexo não acessa contas bancárias nem realiza operações.")

st.title(f"Olá, {profile.get('nome', 'pessoa usuária').split()[0]} ✳")
st.write("Entenda suas movimentações e explore próximos passos financeiros com clareza.")
st.markdown(f'<div class="nexo-note">📊 Dados de demonstração · {month_label()} · valores carregados da pasta <code>data/</code></div>', unsafe_allow_html=True)

outgoing = transactions[transactions["tipo"].str.lower() == "saida"].copy()
incoming = transactions[transactions["tipo"].str.lower() == "entrada"].copy()
expense_total = float(outgoing["valor"].sum())
income_total = float(incoming["valor"].sum())

k1, k2, k3 = st.columns(3)
k1.metric("Patrimônio informado · exemplo", brl(float(profile.get("patrimonio_total", 0))))
k2.metric("Receitas na base", brl(income_total), f"{len(incoming)} registro(s)")
k3.metric("Despesas na base", brl(expense_total), f"{len(outgoing)} registro(s)")

left, right = st.columns([1.25, 1])
with left:
    st.subheader("Despesas por categoria")
    if outgoing.empty:
        st.info("Não há despesas na base.")
    else:
        category_totals = outgoing.groupby("categoria")["valor"].sum().sort_values(ascending=False)
        display_categories = category_totals.rename(index={
            "moradia": "Moradia", "alimentacao": "Alimentação", "lazer": "Lazer",
            "saude": "Saúde", "transporte": "Transporte", "outros": "Outros",
        })
        st.bar_chart(display_categories, color="#5b8965")
        st.dataframe(display_categories.to_frame("Total (R$)").style.format("{:.2f}"), use_container_width=True)
with right:
    st.subheader("Metas do perfil")
    goals = profile.get("metas", [])
    reserve_goal = next((goal for goal in goals if "reserva" in goal.get("meta", "").lower()), None)
    if reserve_goal:
        saved = float(profile.get("reserva_emergencia_atual", 0))
        target = float(reserve_goal.get("valor_necessario", 0))
        progress = min(saved / target, 1.0) if target else 0
        st.markdown(f"**{reserve_goal['meta']}** · {progress:.0%}")
        st.progress(progress)
        st.caption(f"{brl(saved)} informados de {brl(target)}")
        due = pd.to_datetime(reserve_goal.get("prazo"), errors="coerce")
        if pd.notna(due) and due < pd.Timestamp.now():
            st.warning(f"O prazo salvo ({due:%m/%Y}) já passou. Revise a meta antes de usar como plano.")
    for goal in goals:
        if goal is reserve_goal:
            continue
        st.markdown(f"**{goal.get('meta', 'Meta')}**")
        st.caption(f"Alvo de {brl(float(goal.get('valor_necessario', 0)))} · saldo atual não informado")

if not outgoing.empty:
    top_category = outgoing.groupby("categoria")["valor"].sum().sort_values(ascending=False)
    largest_name = str(top_category.index[0]).replace("alimentacao", "alimentação").capitalize()
    largest_value = float(top_category.iloc[0])
    share = largest_value / expense_total if expense_total else 0
    st.info(f"Um ponto para observar: {largest_name} é a maior categoria neste recorte, com {brl(largest_value)} ({share:.0%} das despesas registradas). É um retrato de outubro de 2025, não uma tendência mensal. Pergunte ao Nexo sobre sua meta de reserva para explorar cenários.")

st.subheader("Transações da base")
if not transactions.empty:
    table = transactions.sort_values("data", ascending=False).copy()
    table["data"] = table["data"].dt.strftime("%d/%m/%Y")
    table["categoria"] = table["categoria"].str.replace("alimentacao", "alimentação", regex=False)
    table["valor"] = table["valor"].map(brl)
    st.dataframe(table.rename(columns={"data": "Data", "descricao": "Descrição", "categoria": "Categoria", "valor": "Valor", "tipo": "Tipo"}), hide_index=True, use_container_width=True)

st.markdown("---")
st.subheader("Converse com o Nexo")
st.caption("Faça perguntas sobre os dados demonstrativos ou peça explicações gerais sobre finanças.")
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{"role": "assistant", "content": f"Olá! Sou o Nexo. Posso explicar as transações de {month_label()}, os dados do perfil ou conceitos gerais de investimento. O que você quer entender?"}]
for item in st.session_state.chat_history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

question = st.chat_input("Ex.: quanto gastei com mercado?")
if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Um instante, estou conferindo suas informações..."):
            answer, _used_llm = ollama_answer(question)
        st.markdown(answer)
    st.session_state.chat_history.append({"role": "assistant", "content": answer})

st.markdown("---")
st.caption("Conteúdo educativo. As taxas do catálogo são exemplos não verificados; o Nexo não recomenda ativos nem substitui orientação profissional.")
