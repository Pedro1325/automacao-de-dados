"""Limpeza: só conserta o que dá para consertar com certeza, sem inventar valor."""
import pandas as pd

COLUNAS_NUMERICAS = ["id_venda", "id_produto", "quantidade", "estoque"]


def normalizar_texto(serie):
    """' Eletrônicos ' -> 'eletronicos'. Texto em branco vira vazio (NA)."""
    texto = (
        serie.astype("string")
        .str.normalize("NFKD")
        .str.replace(r"[^\x00-\x7F]", "", regex=True)  # sobra só o que não é acento
        .str.strip()
        .str.lower()
    )
    return texto.replace("", pd.NA)


def converter_numero(serie):
    """Texto -> número. O que não for número vira NaN (a validação rejeita depois)."""
    return pd.to_numeric(serie.str.strip(), errors="coerce")


def converter_preco(serie):
    """'10,50' -> 10.5. Só troca a vírgula decimal; '1.250,50' fica inválido de propósito."""
    return converter_numero(serie.str.replace(",", ".", regex=False))


def converter_data(serie):
    """Aceita só dd/mm/aaaa. '31/02/2026' e 'abc' viram NaT."""
    return pd.to_datetime(serie.str.strip(), format="%d/%m/%Y", errors="coerce")


def limpar(bruto):
    df = bruto.copy()
    for coluna in ("categoria", "filial"):
        df[coluna] = normalizar_texto(df[coluna])
    for coluna in COLUNAS_NUMERICAS:
        df[coluna] = converter_numero(df[coluna])
    df["preco"] = converter_preco(df["preco"])
    df["data_venda"] = converter_data(df["data_venda"])
    return df
