import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from vulpes.engine.risk_engine import analyze

st.set_page_config(page_title="VULPES | Antes do Clique", page_icon="./assets/logo.png", layout="centered")
st.title("VULPES")
st.caption("ANTES DO CLIQUE · Detectando sinais de risco antes que seja tarde.")
st.write("Analise mensagens e endereços suspeitos sem abrir links ou enviar seus dados para serviços externos.")

with st.form("analysis_form"):
    message = st.text_area("Mensagem suspeita", placeholder="Cole aqui o texto recebido...", height=170)
    url = st.text_input("URL suspeita (opcional)", placeholder="https://exemplo.com")
    submitted = st.form_submit_button("Analisar sinais de risco", type="primary", use_container_width=True)

if submitted:
    if not message.strip() and not url.strip():
        st.warning("Informe uma mensagem ou uma URL para iniciar a análise.")
    else:
        result = analyze(message, url)
        st.divider()
        st.subheader("Resultado da análise")
        st.metric("Indicadores de risco", f"{result.score}/100", result.level)
        st.progress(result.score / 100)
        st.caption("Pontuação heurística baseada nos sinais encontrados. Não representa probabilidade de fraude nem comprova que o conteúdo é malicioso.")
        if result.signals:
            st.subheader("O que chamou a atenção")
            for signal in result.signals:
                with st.container(border=True):
                    st.markdown(f"**{signal.title}** · {signal.category}")
                    st.write(signal.description)
                    st.caption(f"Contribuição indicativa: {signal.weight} pontos")
        else:
            st.success("Nenhum dos indicadores implementados foi encontrado.")
        st.subheader("Como se proteger")
        for recommendation in result.recommendations:
            st.markdown(f"- {recommendation}")

st.divider()
st.caption("Ferramenta educativa de análise heurística. Um resultado baixo não garante segurança. Nunca acesse um link suspeito apenas para testá-lo.")
