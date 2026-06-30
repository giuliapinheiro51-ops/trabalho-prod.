import statistics


# ==========================================
# VARIABILIDADE DOS DADOS
# ==========================================

def calcular_variabilidade(demandas):
    """
    Calcula o coeficiente de variação (CV) da série histórica:
    CV = desvio padrão / média

    Quanto maior o CV, mais irregular é a demanda.
    Retorna um valor entre 0 e +infinito (ex.: 0.35 = 35%).
    """

    if len(demandas) < 2:
        return 0.0

    media = statistics.mean(demandas)

    if media == 0:
        return 0.0

    desvio = statistics.stdev(demandas)

    return desvio / media


def alerta_variabilidade(demandas, limiar=0.25):
    """
    Retorna uma mensagem de alerta se o coeficiente de variação
    da demanda for maior que o limiar (padrão: 25%).
    Retorna None se a variabilidade estiver dentro do esperado.
    """

    cv = calcular_variabilidade(demandas)

    if cv > limiar:
        return (
            f"⚠️ Os dados apresentam alta variabilidade "
            f"(coeficiente de variação de {cv * 100:.1f}%). "
            f"As previsões para este produto tendem a ser menos "
            f"confiáveis — considere revisar manualmente antes de "
            f"decidir a produção."
        )

    return None


# ==========================================
# ANÁLISE GERENCIAL
# ==========================================

def recomendar_producao(previsao, ultima_demanda):
    """
    Gera uma recomendação de produção
    comparando a previsão com a última demanda.
    """

    if previsao > ultima_demanda:
        return (
            "📈 A previsão indica aumento da demanda. "
            "Recomenda-se aumentar gradualmente a produção "
            "e verificar a disponibilidade de matéria-prima."
        )

    elif previsao < ultima_demanda:
        return (
            "📉 A previsão indica redução da demanda. "
            "Avalie reduzir a produção para evitar excesso "
            "de estoque e custos desnecessários."
        )

    else:
        return (
            "➡️ A demanda apresenta estabilidade. "
            "Mantenha o planejamento atual."
        )


# ==========================================
# IDENTIFICA A TENDÊNCIA
# ==========================================

def identificar_tendencia(demandas, limiar_relativo=0.03):
    """
    Analisa se a demanda apresenta crescimento, queda ou
    estabilidade, comparando o início e o fim da série.

    O limiar é relativo à média da série (não fixo em unidades),
    para funcionar bem com produtos de escalas diferentes.
    """

    if len(demandas) < 2:
        return "Histórico insuficiente."

    primeira = demandas[0]
    ultima = demandas[-1]
    media = statistics.mean(demandas)

    diferenca = ultima - primeira
    limiar = media * limiar_relativo if media > 0 else 5

    if diferenca > limiar:
        return "📈 Tendência de crescimento."

    elif diferenca < -limiar:
        return "📉 Tendência de queda."

    else:
        return "➡️ Tendência de estabilidade."


# ==========================================
# CLASSIFICA O NÍVEL DA DEMANDA
# ==========================================

def classificar_demanda(previsao):

    if previsao >= 200:
        return "Alta"

    elif previsao >= 100:
        return "Média"

    else:
        return "Baixa"


# ==========================================
# ESCOLHE O MELHOR MÉTODO (MENOR ERRO)
# ==========================================

def melhor_metodo(erros):
    """
    Recebe um dicionário {nome_do_metodo: erro_mae} e retorna
    o nome do método com o MENOR erro (mais preciso).

    Métodos com erro None (sem dados suficientes para testar)
    são ignorados.
    """

    validos = {
        nome: erro
        for nome, erro in erros.items()
        if erro is not None
    }

    if not validos:
        return None

    return min(validos, key=validos.get)


# ==========================================
# RESUMO EXECUTIVO
# ==========================================

def gerar_resumo(produto, metodo, previsao, demandas):
    """
    Gera um pequeno relatório para o gestor.
    'previsao' deve ser o valor previsto da última semana
    do horizonte solicitado (ou o único valor, se n_semanas=1).
    """

    tendencia = identificar_tendencia(demandas)
    nivel = classificar_demanda(previsao)
    alerta = alerta_variabilidade(demandas)

    texto = f"""
Produto analisado: {produto}

Método utilizado:
{metodo}

Previsão (fim do horizonte):
{previsao:.2f} unidades

Classificação da demanda:
{nivel}

Situação observada (tendência histórica):
{tendencia}

Recomendação:

{recomendar_producao(previsao, demandas[-1])}
"""

    if alerta:
        texto += f"\n{alerta}\n"

    return texto