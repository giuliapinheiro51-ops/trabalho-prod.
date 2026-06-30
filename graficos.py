import plotly.graph_objects as go


def grafico_demanda(demandas, previsoes):
    """
    Plota o histórico de demandas e a previsão futura.

    'previsoes' pode ser um único número (compatibilidade) ou
    uma lista com vários valores futuros (uma por semana prevista).
    """

    if not isinstance(previsoes, (list, tuple)):
        previsoes = [previsoes]

    semanas_historico = list(range(1, len(demandas) + 1))

    semanas_previsao = list(
        range(
            len(demandas) + 1,
            len(demandas) + 1 + len(previsoes)
        )
    )

    fig = go.Figure()

    # Histórico
    fig.add_trace(
        go.Scatter(
            x=semanas_historico,
            y=demandas,
            mode="lines+markers",
            name="Histórico",
            line=dict(color="#1f77b4")
        )
    )

    # Conecta o último ponto histórico ao primeiro ponto previsto,
    # para o gráfico não ficar com um "buraco" entre as duas linhas
    x_previsao = [semanas_historico[-1]] + semanas_previsao
    y_previsao = [demandas[-1]] + list(previsoes)

    # Previsão
    fig.add_trace(
        go.Scatter(
            x=x_previsao,
            y=y_previsao,
            mode="lines+markers",
            name="Previsão",
            line=dict(color="#ff7f0e", dash="dash"),
            marker=dict(size=10)
        )
    )

    fig.update_layout(
        title="Evolução da Demanda",
        xaxis_title="Semana",
        yaxis_title="Quantidade",
        template="plotly_white"
    )

    return fig
