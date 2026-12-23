import pandas as pd

from src.pipeline import processar


def venda(**campos):
    """Uma linha válida do CSV (tudo texto, como na leitura). Sobrescreva o que quiser testar."""
    base = {
        "id_venda": "1",
        "id_produto": "1",
        "categoria": "casa",
        "filial": "cumbica",
        "quantidade": "1",
        "preco": "10,50",
        "data_venda": "10/01/2026",
        "estoque": "50",
    }
    base.update(campos)
    return base


def processar_linhas(*linhas):
    return processar(pd.DataFrame(list(linhas), dtype=str))
