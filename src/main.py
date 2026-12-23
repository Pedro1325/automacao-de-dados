from pathlib import Path

from src.pipeline import carregar, processar
from src.relatorio import gerar_relatorio

ENTRADA = Path("data/vendas.csv")
SAIDA = Path("output/relatorio_vendas.xlsx")


def main():
    bruto = carregar(ENTRADA)
    validas, inconsistencias = processar(bruto)
    gerar_relatorio(validas, inconsistencias, SAIDA)
    print(f"Linhas lidas: {len(bruto)}")
    print(f"Vendas válidas: {len(validas)}")
    print(f"Inconsistências: {len(inconsistencias)}")
    print(f"Relatório: {SAIDA}")


if __name__ == "__main__":
    main()
