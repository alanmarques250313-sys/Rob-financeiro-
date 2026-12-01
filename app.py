
import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(
    page_title="Meu Robô Financeiro",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Meu Robô Financeiro")
st.caption("Monitoramento e análise de mercados - versão 1")

st.warning(
    "Modo de simulação. Este sistema não realiza "
    "compras nem vendas com dinheiro real."
)

ativos_padrao = [
    "PETR4.SA",
    "VALE3.SA",
    "AAPL",
    "BTC-USD",
    "ETH-USD",
    "EURBRL=X"
]

ativos = st.multiselect(
    "Escolha os ativos para acompanhar:",
    options=ativos_padrao,
    default=ativos_padrao
)

def analisar_ativo(ativo):
    dados = yf.download(
        ativo,
        period="6mo",
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if dados.empty:
        return None

    fechamento = dados["Close"]

    if isinstance(fechamento, pd.DataFrame):
        fechamento = fechamento.iloc[:, 0]

    fechamento = fechamento.dropna()

    if len(fechamento) < 50:
        return None

    mm20 = fechamento.rolling(20).mean()
    mm50 = fechamento.rolling(50).mean()

    variacao = fechamento.diff()
    ganhos = variacao.clip(lower=0)
    perdas = -variacao.clip(upper=0)

    media_ganhos = ganhos.rolling(14).mean()
    media_perdas = perdas.rolling(14).mean()

    denominador = media_perdas.replace(0, float("nan"))
    rs = media_ganhos / denominador
    rsi = 100 - (100 / (1 + rs))

    preco = float(fechamento.iloc[-1])
    valor_mm20 = float(mm20.iloc[-1])
    valor_mm50 = float(mm50.iloc[-1])
    valor_rsi = float(rsi.iloc[-1])

    if pd.isna(valor_rsi):
        return None

    if valor_mm20 > valor_mm50 and preco > valor_mm20 and valor_rsi < 70:
        sinal = "POSSÍVEL COMPRA"
    elif valor_mm20 < valor_mm50 and preco < valor_mm20 and valor_rsi > 30:
        sinal = "POSSÍVEL VENDA"
    else:
        sinal = "AGUARDAR"

    return {
        "Ativo": ativo,
        "Preço": preco,
        "RSI": valor_rsi,
        "Média 20": valor_mm20,
        "Média 50": valor_mm50,
        "Sinal": sinal
    }

if st.button("🔄 Analisar mercados", type="primary"):
    resultados = []

    with st.spinner("Consultando os mercados..."):
        for ativo in ativos:
            try:
                resultado = analisar_ativo(ativo)

                if resultado:
                    resultados.append(resultado)
            except Exception:
                st.warning(f"Não foi possível consultar {ativo}.")

    if resultados:
        tabela = pd.DataFrame(resultados)

        st.subheader("Resultados da análise")

        st.dataframe(
            tabela,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Detalhes dos ativos")

        for item in resultados:
            with st.expander(item["Ativo"]):
                st.write("Sinal:", item["Sinal"])
                st.write(f"Preço: {item['Preço']:.4f}")
                st.write(f"RSI: {item['RSI']:.2f}")

                st.info(
                    "Este sinal é apenas informativo. "
                    "Não representa uma recomendação "
                    "de investimento."
                )
    else:
        st.info("Não foi possível obter dados para os ativos selecionados.")

st.divider()

st.subheader("Próximas funções")

st.write("✅ Monitoramento de ativos")
st.write("✅ Análise com médias móveis e RSI")
st.write("⬜ Histórico de operações simuladas")
st.write("⬜ Aprovação individual de ordens")
st.write("⬜ Alertas automáticos")
st.write("⬜ Gestão de risco")
