import streamlit as st

st.set_page_config(
    page_title="VULPES | Antes do Clique",
    page_icon="🦊",
    layout="wide"
)

st.title("VULPES")
st.subheader("Antes do Clique")
st.write("Detectando ameaças antes que seja tarde.")

st.info(
    "Cole uma mensagem ou URL suspeita para analisar "
    "possíveis sinais de golpes digitais."
)

mensagem = st.text_area(
    "Mensagem suspeita",
    placeholder="Cole aqui o conteúdo que deseja analisar..."
)

url = st.text_input(
    "URL suspeita (opcional)",
    placeholder="https://exemplo.com"
)

if st.button("Analisar conteúdo"):
    if mensagem.strip() or url.strip():
        st.warning("O motor de análise ainda está em desenvolvimento.")
    else:
        st.error("Insira uma mensagem ou URL para continuar.")
