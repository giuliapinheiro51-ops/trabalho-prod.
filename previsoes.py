import numpy as np


# ==========================================
# VALIDAÇÃO
# ==========================================

def validar_demandas(demandas):
    """
    Valida a lista de demandas históricas.
    Lança ValueError com mensagem amigável se algo estiver errado.
    """

    if demandas is None or len(demandas) == 0:
        raise ValueError("Informe ao menos um valor de demanda.")

    if any(d < 0 for d in demandas):
        raise ValueError(
            "Valores negativos não são válidos para demanda. "
            "Verifique os números digitados."
        )


# ==========================================
# MÉDIA MÓVEL SIMPLES
# ==========================================

def media_movel(demandas, n_semanas=1, janela=3):
    """
    Calcula a Média Móvel Simples para 'n_semanas' à frente.
    Cada nova previsão entra na janela para calcular a próxima
    (previsão recursiva).

    Retorna uma lista com 'n_semanas' valores.
    Se não houver dados suficientes para a janela, retorna
    uma lista de None.
    """

    if len(demandas) < janela:
        return [None] * n_semanas

    serie = list(demandas)
    previsoes = []

    for _ in range(n_semanas):
        valor = sum(serie[-janela:]) / janela
        previsoes.append(valor)
        serie.append(valor)

    return previsoes


# ==========================================
# SUAVIZAÇÃO EXPONENCIAL
# ==========================================

def suavizacao_exponencial(demandas, n_semanas=1, alfa=0.3):
    """
    Calcula a previsão utilizando Suavização Exponencial Simples.

    Como o método não tem componente de tendência, a previsão
    para todas as semanas futuras é constante e igual ao último
    nível suavizado (comportamento padrão do SES).

    Retorna uma lista com 'n_semanas' valores.
    """

    if len(demandas) == 0:
        return [None] * n_semanas

    nivel = demandas[0]

    for demanda in demandas[1:]:
        nivel = alfa * demanda + (1 - alfa) * nivel

    return [nivel] * n_semanas


# ==========================================
# REGRESSÃO LINEAR
# ==========================================

def regressao_linear(demandas, n_semanas=1):
    """
    Calcula a previsão utilizando Regressão Linear,
    projetando 'n_semanas' à frente.

    Retorna uma lista com 'n_semanas' valores.
    """

    if len(demandas) < 2:
        return [None] * n_semanas

    semanas = np.arange(1, len(demandas) + 1)
    a, b = np.polyfit(semanas, demandas, 1)

    previsoes = []

    for i in range(1, n_semanas + 1):
        proxima_semana = len(demandas) + i
        previsoes.append(a * proxima_semana + b)

    return previsoes


# ==========================================
# COMPARAÇÃO DE MÉTODOS (BACKTESTING)
# ==========================================

METODOS = {
    "Média Móvel Simples": media_movel,
    "Suavização Exponencial": suavizacao_exponencial,
    "Regressão Linear": regressao_linear,
}


def calcular_erro_mae(func_previsao, demandas, minimo_historico=3):
    """
    Faz backtesting "um passo à frente": para cada ponto da série
    (a partir de 'minimo_historico'), usa apenas os dados anteriores
    para prever o próximo valor e compara com o valor real.

    Retorna o MAE (erro absoluto médio) do método, ou None se não
    houver dados suficientes para nenhuma rodada de teste.
    """

    erros = []

    for i in range(minimo_historico, len(demandas)):
        historico = demandas[:i]
        valor_real = demandas[i]

        previsao = func_previsao(historico, n_semanas=1)[0]

        if previsao is not None:
            erros.append(abs(previsao - valor_real))

    if not erros:
        return None

    return sum(erros) / len(erros)


def comparar_metodos(demandas, minimo_historico=3):
    """
    Calcula o erro (MAE) de cada método via backtesting.

    Retorna um dicionário {nome_do_metodo: erro_mae_ou_None}.
    """

    resultados = {}

    for nome, func in METODOS.items():
        resultados[nome] = calcular_erro_mae(
            func, demandas, minimo_historico=minimo_historico
        )

    return resultados