"""Integração: o CSV fictício de verdade, do começo ao fim, incluindo o Excel."""
from pathlib import Path

from openpyxl import load_workbook

from src.pipeline import carregar, processar
from src.relatorio import gerar_relatorio

CSV = Path("data/vendas.csv")


def test_csv_ficticio_separa_validas_e_inconsistencias():
    bruto = carregar(CSV)
    validas, inconsistencias = processar(bruto)

    assert len(bruto) == 13
    assert len(validas) + len(inconsistencias) == len(bruto)
    assert sorted(validas["id_venda"]) == [1, 2, 4, 9, 13]
    assert len(inconsistencias) == 8


def test_cada_erro_do_csv_cai_no_motivo_certo():
    _, inconsistencias = processar(carregar(CSV))
    motivos = inconsistencias.set_index("linha_csv")["motivo"]

    assert "preço ausente" in motivos[6]
    assert "quantidade menor ou igual a zero" in motivos[7]
    assert "data_venda" in motivos[8]
    assert "estoque ausente" in motivos[9]
    assert "id_venda duplicado" in motivos[11]
    assert "categorias diferentes" in motivos[4]
    assert "categorias diferentes" in motivos[12]
    assert "data_venda" in motivos[13]


def test_relatorio_excel_tem_as_abas_e_os_numeros(tmp_path):
    validas, inconsistencias = processar(carregar(CSV))
    caminho = tmp_path / "relatorio.xlsx"

    gerar_relatorio(validas, inconsistencias, caminho)

    livro = load_workbook(caminho)
    assert livro.sheetnames == ["Resumo", "Vendas válidas", "Inconsistências", "Por categoria"]
    assert livro["Vendas válidas"].max_row == len(validas) + 1
    assert livro["Inconsistências"].max_row == len(inconsistencias) + 1
    assert livro["Resumo"]["B2"].value == 13
