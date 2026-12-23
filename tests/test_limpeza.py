"""Regras de limpeza: o que o script conserta sozinho (a linha continua válida)."""
import pandas as pd
import pytest

from tests.conftest import processar_linhas, venda


@pytest.mark.parametrize(
    "escrito",
    ["Eletrônicos", " eletronicos ", "ELETRONICOS", "  ELETRÔNICOS"],
)
def test_categoria_e_normalizada(escrito):
    validas, inconsistencias = processar_linhas(venda(categoria=escrito))

    assert inconsistencias.empty
    assert validas.loc[0, "categoria"] == "eletronicos"


def test_variacoes_da_mesma_categoria_nao_geram_conflito():
    validas, inconsistencias = processar_linhas(
        venda(id_venda="1", id_produto="7", categoria="Eletrônicos"),
        venda(id_venda="2", id_produto="7", categoria=" eletronicos "),
    )

    assert inconsistencias.empty
    assert len(validas) == 2


def test_preco_com_virgula_vira_numero():
    validas, _ = processar_linhas(venda(preco="10,50"))

    assert validas.loc[0, "preco"] == 10.5


def test_espacos_nas_pontas_dos_numeros_sao_ignorados():
    validas, inconsistencias = processar_linhas(venda(quantidade=" 3 ", estoque="8 "))

    assert inconsistencias.empty
    assert validas.loc[0, "quantidade"] == 3


def test_data_vira_datetime():
    validas, _ = processar_linhas(venda(data_venda="10/01/2026"))

    assert validas.loc[0, "data_venda"] == pd.Timestamp(2026, 1, 10)


def test_total_e_quantidade_vezes_preco():
    validas, _ = processar_linhas(venda(quantidade="3", preco="10,00"))

    assert validas.loc[0, "total"] == 30.0
