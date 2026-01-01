# Desafio Técnico — ETL com PySpark

Pipeline de ETL (Extract, Transform, Load) desenvolvido em Python, utilizando PySpark para integrar dados de clientes e vendas, gerando relatórios financeiros com precisão e consistência.

## Sobre o Projeto

O objetivo deste projeto é consolidar dados de vendas (arquivo posicional TXT) e clientes (CSV), aplicando regras de negócio para gerar:
1.  **Resumo por Cliente:** Total gasto, quantidade de compras e ticket médio.
2.  **Balanço por Produto:** Performance de vendas por item.

### Detalhes Técnicos Implementados
* **Ambiente Conteinerizado:** Todo o ambiente (Spark Master, Workers e Job Submitter) roda via Docker, garantindo reprodutibilidade zero-setup.
* **Contrato de Dados:** O código garante que a saída obedeça estritamente à tipagem definida, prevenindo erros de regressão.
* **Precisão Financeira:** Tratamento de valores monetários utilizando `Decimal(10,2)` para evitar erros de ponto flutuante comuns em `Floats`.
* **Qualidade de Código:** Testes unitários cobrindo parser e regras de negócio utilizando `chispa` para comparação de DataFrames.
* **Automação:** Makefile para orquestração de comandos (setup, seed de dados, testes e execução).

## Estrutura do Projeto

```text
.
├── docker/              # Definições de Infraestrutura (Dockerfile)
├── jobs/                # Scripts de orquestração (Entrypoints)
├── src/                 # Código modularizado (Lógica, Schemas, Utils)
├── scripts/             # Scripts auxiliares (Gerador de massa de dados para demonstração)
├── tests/               # Testes unitários
├── data/                # Volumes de entrada e saída (ignorados no git)
├── docker-compose.yml   # Definição do Cluster Spark
├── Makefile             # Comandos de automação
└── requirements.txt     # Dependências Python
```

## Como Rodar

Pré-requisitos: `Docker` e `Docker Compose` instalados.

### 1. Subir o Ambiente

Inicia o cluster Spark (Master + 2 Workers).

```bash
make run
```

### 2. Gerar Dados de Demonstração (Seed)

Popula a pasta `data/input` com arquivos fake (`clientes.csv` e `vendas.txt`) para demonstração.

```bash
make seed
```

### 3. Rodar Testes Unitários

Executa testes unitários e de integração, validando regras de entrada e saída.

```bash
make test
```

### 4. Executar o ETL

Processa os dados e salva os resultados em `data/output`.

```bash
make etl
```

Ao finalizar, os arquivos processados estarão disponíveis na pasta `data/output` com nomes amigáveis:

* `resumo_clientes.csv`
* `balanco_produtos.csv`

---

## Exemplo de Dados

### Entrada

**clientes.csv**

```csv
cliente_id,nome,data_nascimento
1,João Silva,1980-05-12
2,Maria Souza,1995-07-30
```

**vendas.txt (Posicional)**
*Layout: venda_id(5), cliente_id(5), produto_id(5), valor(8), data(8)*

```text
0000110001000011234520230401
0000210002000021200020230403
```

### Saída Gerada

**resumo_clientes.csv**

```csv
cliente_id,nome,total_vendas,quantidade_vendas,ticket_medio
1,João Silva,123.45,1,123.45
2,Maria Souza,120.00,1,120.00
```

**balanco_produtos.csv**

```csv
produto_id,total_vendas_produto,quantidade_vendas_produto,ticket_medio_produto
1,123.45,1,123.45
2,120.00,1,120.00
```

---