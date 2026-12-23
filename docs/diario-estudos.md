# Diário de estudos

## 2026-12-21 — Ambiente (venv) e CSV fictício sujo

**Objetivo da sessão:** montar o ambiente do projeto (venv + dependências) e criar o CSV fictício com erros de propósito.

### O que foi feito
- Criado o `.venv` e ativado (`.venv\Scripts\Activate.ps1`).
- Criado o `requirements.txt` com `pandas`, `openpyxl`, `pytest`; instalado com `pip install -r requirements.txt` (13 pacotes no total, contando dependências).
- Criado `data/vendas.csv` com 8 colunas (`id_venda;id_produto;categoria;filial;quantidade;preco;data_venda;estoque`), separador `;`, decimal com vírgula, 13 linhas com erros de propósito.
- Decisões de modelo: `categoria` fica como texto (para treinar limpeza); `id_venda` identifica cada venda (repetido = inconsistência); `id_produto` repetido não é erro (várias vendas do mesmo produto), mas o mesmo produto com duas categorias é.

### Onde travou e como destravou
- Rodou `pip install -r` na pasta errada (dentro do `.venv`, depois em `Projetos_pessoais`): o pip procura o arquivo na pasta atual, como o npm com o `package.json`.
- O `requirements.txt` ficou vazio (0 bytes) por várias tentativas; `pip install -r` com arquivo vazio "funciona" sem instalar nada. Destravou escrevendo o conteúdo com `Set-Content` e conferindo com `type`.
- O CSV: a primeira tentativa misturou `,` e `;` (9 campos em vez de 8). O Claude escreveu o arquivo a pedido dele; o exercício de achar os erros ficou pendente.
- Pensou primeiro em prevenir erro no front; foi apresentada a ideia de que o script Python é o "back" e valida tudo mesmo assim.

### Explicação dele do conceito central (palavras dele)
1. venv: "serve para criar ambiente virtual isolado". (Ainda falta ligar ao porquê: evitar conflito de versões entre projetos; ele já tinha dito "onda de problemas" no início.)
2. requirements.txt: "basicamente é o package json". (Falta o ajuste: `pip install` não escreve no arquivo, quem mantém a lista é ele.)
3. Por que o `pip list` mostra mais pacotes do que os 3 escritos: "não sei responder agora". **Pendente.**

### Pendências e próximo passo combinado
- Revisar as 3 perguntas de domínio acima (especialmente a 3: dependências das dependências, como o `node_modules`).
- Achar, sem ajuda, a linha de cada erro em `data/vendas.csv` e dizer se é "consertar" ou "inconsistência".
- Próxima frente: ler o CSV com `pd.read_csv(..., sep=";")` e inspecionar (`head`, `dtypes`, `isna`). Sem commit; o diff é revisado por ele.

## 2026-12-23 — Leitura do CSV, regras e projeto completo

**Objetivo da sessão:** retomar o projeto: decidir o que se conserta e o que vira inconsistência, ler o CSV com pandas e, a pedido do Pedro, desenvolver o restante e escrever o README.

### O que foi feito
- `src/inspecionar.py`: leitura com `pd.read_csv('data/vendas.csv', sep=';')`, `head()` e `info()`. O caminho foi corrigido pelo Claude a pedido dele. O `info()` mostrou `preco` e `data_venda` como texto e `estoque` como float (por causa do vazio).
- A pedido do Pedro, o Claude desenvolveu o pipeline: `src/limpeza.py`, `src/validacao.py`, `src/pipeline.py`, `src/relatorio.py`, `src/main.py`.
- Testes em `tests/` (39, todos passando com `python -m pytest`); relatório gerado em `output/relatorio_vendas.xlsx` com 4 abas.
- `README.md` detalhado, `pytest.ini` e `.gitignore`. Nenhum commit foi feito.
- Resultado do CSV de exemplo: 13 linhas lidas, 5 válidas, 8 inconsistências.

### Onde o Pedro travou e como destravou
- Caminho do arquivo: usou `'data.csv'`, depois `'vendas.csv'`; o certo é `data/vendas.csv` a partir da raiz. Quem corrigiu foi o Claude, a pedido dele.
- Vazio vs zero: para o preço vazio, propôs `set preco = 0` e `NOT NULL DEFAULT 0`. A regra do projeto proíbe trocar por zero (o zero esconde o problema, o vazio avisa). A pergunta C ficou sem resposta dele; o código adotou a decisão conservadora (inconsistência).
- Pediu para pular as perguntas e ir para o código; os conceitos ficaram para depois.

### Explicação dele do conceito central (palavras dele)
- Caso A (caixa): "eu posso usar um toLowerCase" (faltou perceber que o acento continua diferente).
- Caso B (espaço): "pra tirar as pontas eu uso o .TRIM" (certo; no pandas é `.str.strip()`).
- Casos C e D: sem resposta própria. **Pendente: ele explicar com as próprias palavras o critério "consertar vs inconsistência".**

### Próximo passo combinado
- Ler `README.md` e `src/validacao.py` e explicar, sem olhar, por que `preço vazio` é inconsistência e `Eletrônicos` é conserto.
- Rodar `python -m pytest` e `python -m src.main`; revisar o diff antes de qualquer commit.
- Escolher uma regra e escrever sozinho o teste e a regra (por exemplo, `quantidade` com valor decimal) para praticar o ciclo.
