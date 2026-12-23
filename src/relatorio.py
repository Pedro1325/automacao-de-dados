"""Gera o relatório Excel com 4 abas: Resumo, Vendas válidas, Inconsistências, Por categoria."""
import pandas as pd
from openpyxl.styles import Font, PatternFill

COLUNAS_MOEDA = {"preco", "total", "faturamento"}


def montar_resumo(validas, inconsistencias):
    return pd.DataFrame(
        {
            "indicador": [
                "Linhas lidas",
                "Vendas válidas",
                "Inconsistências",
                "Faturamento das vendas válidas",
            ],
            "valor": [
                len(validas) + len(inconsistencias),
                len(validas),
                len(inconsistencias),
                round(float(validas["total"].sum()), 2),
            ],
        }
    )


def montar_motivos(inconsistencias):
    contagem = inconsistencias["motivo"].str.split("; ").explode().value_counts()
    return contagem.rename_axis("motivo").reset_index(name="ocorrencias")


def montar_por_categoria(validas):
    return (
        validas.groupby("categoria")
        .agg(vendas=("id_venda", "count"), quantidade=("quantidade", "sum"), faturamento=("total", "sum"))
        .round(2)
        .reset_index()
    )


def _formatar(planilha):
    for celula in planilha[1]:
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = PatternFill("solid", fgColor="305496")
    planilha.freeze_panes = "A2"
    for coluna in planilha.columns:
        valores = [len(str(c.value)) for c in coluna if c.value is not None]
        planilha.column_dimensions[coluna[0].column_letter].width = max(valores, default=8) + 2
        if coluna[0].value in COLUNAS_MOEDA:
            for celula in coluna[1:]:
                celula.number_format = "#,##0.00"


def gerar_relatorio(validas, inconsistencias, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(caminho, engine="openpyxl", datetime_format="DD/MM/YYYY") as escritor:
        montar_resumo(validas, inconsistencias).to_excel(escritor, sheet_name="Resumo", index=False)
        montar_motivos(inconsistencias).to_excel(escritor, sheet_name="Resumo", index=False, startcol=3)
        validas.to_excel(escritor, sheet_name="Vendas válidas", index=False)
        inconsistencias.to_excel(escritor, sheet_name="Inconsistências", index=False)
        montar_por_categoria(validas).to_excel(escritor, sheet_name="Por categoria", index=False)
        for planilha in escritor.book.worksheets:
            _formatar(planilha)
