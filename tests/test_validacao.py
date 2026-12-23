"""Regras de validação: o que o script NÃO sabe consertar vai para a lista de inconsistências."""
import pytest

from tests.conftest import processar_linhas, venda


@pytest.mark.parametrize(
    "campos, motivo",
    [
        ({"preco": None}, "preço ausente ou inválido"),
        ({"preco": "abc"}, "preço ausente ou inválido"),
        ({"preco": "1.250,50"}, "preço ausente ou inválido"),
        ({"preco": "0"}, "preço menor ou igual a zero"),
        ({"preco": "-5,00"}, "preço menor ou igual a zero"),
        ({"quantidade": None}, "quantidade ausente ou inválida"),
        ({"quantidade": "-2"}, "quantidade menor ou igual a zero"),
        ({"quantidade": "0"}, "quantidade menor ou igual a zero"),
        ({"estoque": None}, "estoque ausente ou inválido"),
        ({"estoque": "-1"}, "estoque negativo"),
        ({"data_venda": "31/02/2026"}, "data_venda ausente ou inválida"),
        ({"data_venda": "abc"}, "data_venda ausente ou inválida"),
        ({"data_venda": "2026-01-10"}, "data_venda ausente ou inválida"),
        ({"data_venda": None}, "data_venda ausente ou inválida"),
        ({"categoria": None}, "categoria ausente"),
        ({"categoria": "   "}, "categoria ausente"),
        ({"filial": None}, "filial ausente"),
        ({"id_venda": None}, "id_venda ausente ou inválido"),
        ({"id_venda": "1,5"}, "id_venda ausente ou inválido"),
        ({"id_produto": None}, "id_produto ausente ou inválido"),
    ],
)
def test_linha_com_problema_vai_para_inconsistencias_com_motivo(campos, motivo):
    validas, inconsistencias = processar_linhas(venda(**campos))

    assert validas.empty
    assert len(inconsistencias) == 1
    assert motivo in inconsistencias.loc[0, "motivo"]


def test_preco_vazio_nao_vira_zero_nem_some():
    linha_sem_preco = venda(id_venda="5", preco=None)
    validas, inconsistencias = processar_linhas(venda(id_venda="1"), linha_sem_preco)

    assert len(validas) == 1
    assert len(inconsistencias) == 1
    assert inconsistencias.loc[0, "id_venda"] == "5"
    assert (validas["preco"] != 0).all()


def test_inconsistencia_guarda_o_valor_original_e_a_linha_do_csv():
    _, inconsistencias = processar_linhas(venda(), venda(id_venda="2", preco="abc"))

    assert inconsistencias.loc[0, "preco"] == "abc"
    assert inconsistencias.loc[0, "linha_csv"] == 3  # cabeçalho = 1, primeira venda = 2


def test_id_venda_duplicado_mantem_a_primeira_e_rejeita_a_repetida():
    validas, inconsistencias = processar_linhas(
        venda(id_venda="3", id_produto="1"),
        venda(id_venda="3", id_produto="2"),
    )

    assert len(validas) == 1
    assert validas.loc[0, "id_produto"] == 1
    assert inconsistencias.loc[0, "motivo"] == "id_venda duplicado"
    assert inconsistencias.loc[0, "linha_csv"] == 3


def test_mesmo_produto_em_vendas_diferentes_nao_e_duplicata():
    validas, inconsistencias = processar_linhas(
        venda(id_venda="1", id_produto="9"),
        venda(id_venda="2", id_produto="9"),
    )

    assert inconsistencias.empty
    assert len(validas) == 2


def test_produto_com_duas_categorias_rejeita_as_duas_linhas():
    validas, inconsistencias = processar_linhas(
        venda(id_venda="1", id_produto="3", categoria="eletronicos"),
        venda(id_venda="2", id_produto="3", categoria="moda"),
        venda(id_venda="3", id_produto="4", categoria="casa"),
    )

    assert list(validas["id_venda"]) == [3]
    assert set(inconsistencias["id_venda"]) == {"1", "2"}
    assert (inconsistencias["motivo"] == "id_produto com categorias diferentes").all()


def test_linha_com_varios_problemas_lista_todos_os_motivos():
    _, inconsistencias = processar_linhas(venda(preco=None, quantidade="-1", data_venda="abc"))

    motivo = inconsistencias.loc[0, "motivo"]
    assert "preço ausente ou inválido" in motivo
    assert "quantidade menor ou igual a zero" in motivo
    assert "data_venda ausente ou inválida" in motivo


def test_nenhuma_linha_se_perde():
    linhas = [
        venda(id_venda="1"),
        venda(id_venda="2", preco=None),
        venda(id_venda="3", quantidade="-2"),
        venda(id_venda="4", data_venda="abc"),
    ]
    validas, inconsistencias = processar_linhas(*linhas)

    assert len(validas) + len(inconsistencias) == len(linhas)
