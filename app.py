import streamlit as st
import pandas as pd

from previsoes import (
    media_movel,
    suavizacao_exponencial,
    regressao_linear,
    validar_demandas,
    comparar_metodos,
    METODOS
)

from analise import (
    identificar_tendencia,
    alerta_variabilidade,
    melhor_metodo,
    gerar_resumo
)

from graficos import grafico_demanda

# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Previsor de Demanda Semanal",
    page_icon="📈",
    layout="wide"
)

# ==========================================
# TÍTULO
# ==========================================

st.title("📈 Previsor de Demanda Semanal")

st.markdown("""
Este aplicativo auxilia no **Planejamento da Produção**
utilizando métodos simples de previsão de demanda.

Preencha os dados abaixo e gere uma previsão para as próximas semanas.
""")

st.divider()

# ==========================================
# ENTRADAS
# ==========================================

col1, col2 = st.columns(2)

with col1:

    produto = st.text_input(
        "Nome do Produto",
        placeholder="Ex.: Camiseta Básica"
    )

    semanas_previsao = st.number_input(
        "Quantas semanas deseja prever?",
        min_value=1,
        max_value=12,
        value=4
    )

with col2:

    metodo = st.selectbox(
        "Método de Previsão",
        [
            "Média Móvel Simples",
            "Suavização Exponencial",
            "Regressão Linear"
        ]
    )

st.subheader("Demandas Históricas")

historico = st.text_area(
    "Digite as demandas separadas por vírgula",
    placeholder="120,125,130,128,135,140,145,150"
)

st.divider()

# ==========================================
# BOTÃO
# ==========================================

if st.button("Gerar Previsão"):

    if produto.strip() == "":
        st.warning("Informe o nome do produto.")
        st.stop()

    if historico.strip() == "":
        st.warning("Informe as demandas históricas.")
        st.stop()

    try:

        demandas = [
            float(valor.strip())
            for valor in historico.split(",")
            if valor.strip() != ""
        ]

        # ==========================================
        # VALIDAÇÃO (valores negativos, lista vazia)
        # ==========================================

        validar_demandas(demandas)

        st.success("Dados carregados com sucesso!")

        # ==========================================
        # INFORMAÇÕES
        # ==========================================

        st.subheader("📦 Informações")

        col_info1, col_info2 = st.columns(2)

        with col_info1:
            st.write(f"**Produto:** {produto}")

        with col_info2:
            st.write(f"**Método:** {metodo}")

        # ==========================================
        # TABELA DO HISTÓRICO
        # ==========================================

        st.subheader("📋 Demandas Históricas")

        df_historico = pd.DataFrame({
            "Semana": range(1, len(demandas) + 1),
            "Demanda": demandas
        })

        st.dataframe(
            df_historico,
            use_container_width=True,
            hide_index=True
        )

        # ==========================================
        # AVISO DE POUCOS DADOS
        # ==========================================

        if len(demandas) < 3:
            st.warning(
                "Há poucos dados no histórico (mínimo recomendado: 3 "
                "semanas). A Média Móvel e a Regressão Linear podem "
                "não funcionar corretamente com poucos pontos."
            )
            st.stop()

        # ==========================================
        # ALERTA DE VARIABILIDADE
        # ==========================================

        alerta_cv = alerta_variabilidade(demandas)

        if alerta_cv:
            st.warning(alerta_cv)

        # ==========================================
        # GERA PREVISÃO COM O MÉTODO ESCOLHIDO
        # (para 'semanas_previsao' semanas à frente)
        # ==========================================

        funcoes = {
            "Média Móvel Simples": media_movel,
            "Suavização Exponencial": suavizacao_exponencial,
            "Regressão Linear": regressao_linear,
        }

        func_escolhida = funcoes[metodo]
        previsoes = func_escolhida(demandas, n_semanas=int(semanas_previsao))

        if previsoes[0] is None:
            st.error(
                "Não há dados suficientes para calcular a previsão "
                "com o método escolhido."
            )
            st.stop()

        st.divider()

        # ==========================================
        # RESULTADO
        # ==========================================

        st.subheader("📈 Resultado")

        col_r1, col_r2 = st.columns(2)

        with col_r1:
            st.metric(
                label="Previsão para a próxima semana",
                value=f"{previsoes[0]:.2f} unidades"
            )

        with col_r2:
            st.metric(
                label=f"Previsão para a semana +{int(semanas_previsao)}",
                value=f"{previsoes[-1]:.2f} unidades"
            )

        st.caption(f"Método utilizado: {metodo}")

        # ==========================================
        # TABELA DE PREVISÕES
        # ==========================================

        st.subheader("📋 Previsões por Semana")

        df_previsao = pd.DataFrame({
            "Semana": range(
                len(demandas) + 1,
                len(demandas) + 1 + len(previsoes)
            ),
            "Previsão": [round(p, 2) for p in previsoes]
        })

        st.dataframe(
            df_previsao,
            use_container_width=True,
            hide_index=True
        )

        # ==========================================
        # GRÁFICO
        # ==========================================

        st.subheader("📈 Evolução da Demanda")

        fig = grafico_demanda(demandas, previsoes)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ==========================================
        # COMPARAÇÃO ENTRE MÉTODOS
        # ==========================================

        st.subheader("⚖️ Comparação entre Métodos")

        erros = comparar_metodos(demandas)
        vencedor = melhor_metodo(erros)

        df_comparacao = pd.DataFrame({
            "Método": list(erros.keys()),
            "Erro médio (MAE)": [
                f"{v:.2f}" if v is not None else "Dados insuficientes"
                for v in erros.values()
            ]
        })

        st.dataframe(
            df_comparacao,
            use_container_width=True,
            hide_index=True
        )

        if vencedor:
            if vencedor == metodo:
                st.success(
                    f"✅ O método escolhido ({metodo}) é também o que "
                    f"apresentou o menor erro no histórico testado."
                )
            else:
                st.info(
                    f"💡 Com base no histórico, **{vencedor}** apresentou "
                    f"o menor erro médio entre os três métodos. "
                    f"Considere usá-lo para previsões mais precisas."
                )
        else:
            st.caption(
                "Histórico ainda curto para comparar o erro dos métodos "
                "com confiança."
            )

        # ==========================================
        # RECOMENDAÇÃO GERENCIAL
        # ==========================================

        st.subheader("💡 Recomendação Gerencial")

        resumo = gerar_resumo(
            produto=produto,
            metodo=metodo,
            previsao=previsoes[-1],
            demandas=demandas
        )

        st.text(resumo)

    except ValueError as erro:

        st.error(
            f"{erro}\n\n"
            "Verifique se digitou apenas números válidos, "
            "separados por vírgula. Exemplo: 120,125,130,140"
        )
