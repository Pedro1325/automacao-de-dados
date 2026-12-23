"""Validação: cada regra devolve uma máscara (True = linha com problema) e tem um motivo."""
import pandas as pd


def _inteiro_positivo(serie):
    return (serie > 0) & (serie % 1 == 0)


def _categoria_conflitante(df):
    categorias = df.groupby("id_produto")["categoria"].transform("nunique")
    return categorias > 1


REGRAS = {
    "id_venda ausente ou inválido": lambda df: ~_inteiro_positivo(df["id_venda"]),
    "id_venda duplicado": lambda df: df["id_venda"].notna() & df["id_venda"].duplicated(),
    "id_produto ausente ou inválido": lambda df: ~_inteiro_positivo(df["id_produto"]),
    "categoria ausente": lambda df: df["categoria"].isna(),
    "filial ausente": lambda df: df["filial"].isna(),
    "id_produto com categorias diferentes": _categoria_conflitante,
    "quantidade ausente ou inválida": lambda df: df["quantidade"].isna(),
    "quantidade menor ou igual a zero": lambda df: df["quantidade"] <= 0,
    "preço ausente ou inválido": lambda df: df["preco"].isna(),
    "preço menor ou igual a zero": lambda df: df["preco"] <= 0,
    "estoque ausente ou inválido": lambda df: df["estoque"].isna(),
    "estoque negativo": lambda df: df["estoque"] < 0,
    "data_venda ausente ou inválida": lambda df: df["data_venda"].isna(),
}


def calcular_motivos(df):
    """Texto com todos os motivos de cada linha ('' quando a linha está ok)."""
    achados = pd.DataFrame({motivo: regra(df) for motivo, regra in REGRAS.items()})
    motivos = list(achados.columns)
    textos = [
        "; ".join(m for m, achou in zip(motivos, linha) if achou)
        for linha in achados.to_numpy()
    ]
    return pd.Series(textos, index=df.index)
