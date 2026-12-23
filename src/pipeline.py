"""Junta as etapas: ler -> limpar -> validar -> separar."""
import pandas as pd

from src.limpeza import limpar
from src.validacao import calcular_motivos


def carregar(caminho):
    # dtype=str: nada é convertido na leitura, então a linha original nunca se perde
    return pd.read_csv(caminho, sep=";", dtype=str, encoding="utf-8-sig")


def processar(bruto):
    """Devolve (validas, inconsistencias). validas + inconsistencias = todas as linhas lidas."""
    limpo = limpar(bruto)
    motivos = calcular_motivos(limpo)
    com_problema = motivos != ""

    validas = limpo[~com_problema].copy()
    for coluna in ("id_venda", "id_produto"):
        validas[coluna] = validas[coluna].astype(int)
    validas["total"] = (validas["quantidade"] * validas["preco"]).round(2)

    # a lista de inconsistências guarda os valores ORIGINAIS, como vieram no CSV
    inconsistencias = bruto[com_problema].copy()
    inconsistencias.insert(0, "linha_csv", inconsistencias.index + 2)  # +1 cabeçalho, +1 base 1
    inconsistencias["motivo"] = motivos[com_problema]

    return validas.reset_index(drop=True), inconsistencias.reset_index(drop=True)
