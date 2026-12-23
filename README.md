# Automação de dados: limpeza e relatório de vendas

Projeto de estudo e portfólio. Um script em Python/pandas lê uma planilha **fictícia** e bagunçada de
vendas e estoque, limpa o que dá para limpar com segurança, valida o resto, separa as linhas com
problema (com o motivo de cada uma) e gera um relatório Excel pronto para leitura. Cada regra tem teste.

> Todos os dados são inventados. Nenhum dado real de empresa ou de cliente entra neste repositório.

## Sumário

1. [Resultado](#resultado)
2. [Como o fluxo funciona](#como-o-fluxo-funciona)
3. [Como rodar](#como-rodar)
4. [Estrutura do projeto](#estrutura-do-projeto)
5. [Os dados de entrada](#os-dados-de-entrada)
6. [Regras: o que se conserta e o que vira inconsistência](#regras-o-que-se-conserta-e-o-que-vira-inconsistência)
7. [O relatório Excel](#o-relatório-excel)
8. [Testes](#testes)
9. [Decisões de projeto](#decisões-de-projeto)
10. [Limitações e próximos passos](#limitações-e-próximos-passos)

## Resultado

Com o `data/vendas.csv` de exemplo (13 linhas):

| | |
|---|---|
| Linhas lidas | 13 |
| Vendas válidas | 5 |
| Inconsistências | 8 (cada uma com o motivo) |
| Faturamento das vendas válidas | 632,70 |

Entrada: `data/vendas.csv`. Saída: `output/relatorio_vendas.xlsx`.

## Como o fluxo funciona

```
data/vendas.csv
      │
      ▼
  1. LER         pipeline.carregar     tudo como texto, nada se perde na leitura
      │
      ▼
  2. LIMPAR      limpeza.limpar        normaliza texto, converte números e datas
      │
      ▼
  3. VALIDAR     validacao.REGRAS      cada regra marca as linhas com problema + motivo
      │
      ▼
  4. SEPARAR     pipeline.processar    ┌── válidas
      │                                └── inconsistências (valores originais + motivo)
      ▼
  5. RELATÓRIO   relatorio             output/relatorio_vendas.xlsx
```

Analogia para quem vem de C#/TypeScript: a etapa de validar faz o papel do FluentValidation ou do
Zod, e o script Python é a "API" que nunca confia no que chega, mesmo que o front tenha validado.
Separar em duas listas é um `Result<T>`: sucesso de um lado e erro com motivo do outro, sem lançar
exceção e sem perder a linha.

**Invariante do projeto:** `válidas + inconsistências = linhas lidas`. Nenhuma linha some em silêncio.
Há um teste só para isso (`test_nenhuma_linha_se_perde`).

## Como rodar

Pré-requisito: Python 3.13 (testado nele).

```powershell
# 1. criar e ativar o ambiente virtual (uma vez)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. instalar as dependências
pip install -r requirements.txt

# 3. gerar o relatório
python -m src.main

# 4. rodar os testes
python -m pytest
```

Rode os comandos a partir da **raiz do projeto**, porque os caminhos (`data/vendas.csv`) são relativos
a ela. Se o PowerShell bloquear a ativação do venv, rode
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo.

Dependências (`requirements.txt`): `pandas`, `openpyxl` (escrita do `.xlsx`) e `pytest`.

## Estrutura do projeto

```
automacao-dados/
├── data/
│   └── vendas.csv           planilha fictícia suja (entrada)
├── src/
│   ├── limpeza.py           conserta o que tem conserto seguro
│   ├── validacao.py         regras e motivos de rejeição
│   ├── pipeline.py          ler + limpar + validar + separar
│   ├── relatorio.py         monta e formata o Excel
│   ├── main.py              ponto de entrada (python -m src.main)
│   └── inspecionar.py       script de estudo: mostra o que o pandas enxerga no CSV
├── tests/
│   ├── conftest.py          helper que monta linhas de venda para os testes
│   ├── test_limpeza.py      regras de limpeza
│   ├── test_validacao.py    regras de validação
│   └── test_pipeline.py     integração com o CSV real e com o Excel
├── docs/
│   └── diario-estudos.md    diário das sessões de estudo
├── output/                  relatório gerado (ignorado pelo git)
├── pytest.ini
└── requirements.txt
```

## Os dados de entrada

CSV com separador `;`, decimal com vírgula e datas `dd/mm/aaaa`. A leitura é
`pd.read_csv(..., sep=";", dtype=str)`.

| Coluna | Significado |
|---|---|
| `id_venda` | identifica cada venda (não pode repetir) |
| `id_produto` | identifica o produto (pode repetir, vendas diferentes do mesmo produto são normais) |
| `categoria` | categoria do produto, em texto livre |
| `filial` | filial da venda |
| `quantidade` | unidades vendidas |
| `preco` | preço unitário, com vírgula decimal |
| `data_venda` | data da venda |
| `estoque` | estoque restante do produto |

O arquivo de exemplo tem erros de propósito, um de cada tipo, para que cada regra tenha o que
barrar. O CSV usa `dtype=str` na leitura de propósito: assim o pandas não converte nem arredonda nada
sozinho, e a lista de inconsistências mostra exatamente o que veio no arquivo.

## Regras: o que se conserta e o que vira inconsistência

O critério único: **o script sabe o valor certo com certeza?** Se sabe, conserta. Se teria que chutar,
a linha vai para a lista de inconsistências com o motivo.

### Conserta (a linha continua válida)

| Situação | Exemplo | Resultado |
|---|---|---|
| Caixa diferente | `ELETRONICOS` | `eletronicos` |
| Acento | `Eletrônicos` | `eletronicos` |
| Espaços nas pontas | `" eletronicos "` | `eletronicos` |
| Vírgula decimal | `10,50` | `10.5` |
| Espaço em volta de número | `" 3 "` | `3` |
| Data em `dd/mm/aaaa` | `10/01/2026` | data de verdade |

### Vira inconsistência (com o motivo na lista)

| Motivo | Quando |
|---|---|
| `preço ausente ou inválido` | vazio, texto (`abc`) ou formato que não dá para ter certeza (`1.250,50`) |
| `preço menor ou igual a zero` | `0` ou negativo |
| `quantidade ausente ou inválida` | vazia ou não numérica |
| `quantidade menor ou igual a zero` | `0` ou negativa |
| `estoque ausente ou inválido` | vazio ou não numérico |
| `estoque negativo` | menor que zero |
| `data_venda ausente ou inválida` | vazia, `abc`, `31/02/2026` ou outro formato como `2026-01-10` |
| `categoria ausente` / `filial ausente` | vazia ou só espaços |
| `id_venda ausente ou inválido` | vazio, `0`, negativo ou não inteiro |
| `id_venda duplicado` | repetido: a **primeira** ocorrência fica, as seguintes são rejeitadas |
| `id_produto ausente ou inválido` | vazio, `0`, negativo ou não inteiro |
| `id_produto com categorias diferentes` | o mesmo produto em duas categorias (depois de normalizar) |

Uma linha pode ter vários problemas: os motivos aparecem juntos, separados por `; `.

### O que **não** fazemos

- **Não trocamos preço vazio por zero.** Zero é uma informação falsa: o relatório diria que a venda
  faturou nada, e ninguém perceberia depois. Vazio avisa, zero esconde.
- **Não apagamos linhas.** Toda linha rejeitada fica na aba `Inconsistências`.
- **Não adivinhamos formato de preço.** `10.50` e `1.250,50` podem significar coisas diferentes
  conforme o país; só aceitamos a vírgula decimal e rejeitamos o resto.

## O relatório Excel

`output/relatorio_vendas.xlsx` tem 4 abas:

| Aba | Conteúdo |
|---|---|
| **Resumo** | linhas lidas, válidas, inconsistências e faturamento; ao lado, quantas vezes cada motivo apareceu |
| **Vendas válidas** | as linhas aprovadas, já limpas e tipadas, com a coluna `total` (`quantidade × preco`) |
| **Inconsistências** | as linhas rejeitadas com os valores **originais**, o número da linha no CSV (`linha_csv`) e o `motivo` |
| **Por categoria** | número de vendas, quantidade e faturamento por categoria |

Formatação: cabeçalho em destaque, primeira linha congelada, larguras ajustadas, valores em moeda com
duas casas e datas em `dd/mm/aaaa`.

## Testes

```powershell
python -m pytest
```

São 39 testes, divididos por responsabilidade:

- `test_limpeza.py`: um teste por conserto (caixa, acento, espaços, vírgula, data, total).
- `test_validacao.py`: um caso por motivo de rejeição, além de: preço vazio não vira zero nem some,
  duplicata mantém a primeira, mesmo produto em vendas diferentes é válido, vários motivos juntos e
  "nenhuma linha se perde".
- `test_pipeline.py`: roda o `data/vendas.csv` de verdade, confere que cada erro caiu no motivo certo
  e que o Excel sai com as abas e contagens esperadas.

Regra de ouro do projeto: **regra nova de limpeza ou validação nasce com teste.**

## Decisões de projeto

1. **`categoria` fica como texto livre.** É nela que treinamos limpeza (caixa, acento, espaço). Uma
   tabela de categorias com `id_categoria` fica para uma versão futura.
2. **`id_produto` repetido não é erro.** Numa tabela de vendas o mesmo produto aparece várias vezes.
   O erro é o mesmo produto em duas categorias, ou a mesma venda (`id_venda`) duplicada.
3. **Produto com categorias conflitantes rejeita todas as linhas dele.** O script não tem como saber
   qual das categorias está certa, então não escolhe uma.
4. **Leitura como texto (`dtype=str`).** A conversão é feita por nós, regra por regra, e o valor
   original fica guardado para a lista de inconsistências.
5. **Regras como dados** (`REGRAS` em `validacao.py`): cada regra é um par motivo + função. Adicionar
   uma regra é adicionar uma linha no dicionário e um teste.

## Limitações e próximos passos

- Só lê um arquivo fixo (`data/vendas.csv`); aceitar o caminho por argumento de linha de comando é um
  próximo passo natural.
- Um preço vazio poderia ser recuperado de outra venda do mesmo produto, mas isso seria um chute e
  ficou de fora de propósito.
- Futuramente, depois de a automação estar dominada, uma camada de IA **local** (Ollama, custo zero)
  poderia sugerir correções para as inconsistências. Ela só sugere, e quem decide é uma pessoa.
- Custo zero é regra do projeto: nenhuma API paga, nenhum serviço que exija cartão.
