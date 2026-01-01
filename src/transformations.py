from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from src.schemas import VENDAS_LAYOUT, VENDAS_SCHEMA


def process_vendas_fixed_width(df_raw: DataFrame) -> DataFrame:
    """
    Transforma o dataframe de texto bruto (fixed width) em colunas estruturadas
    baseado no layout definido em schemas.py.
    """
    colunas = []

    for campo, inicio, tamanho, tipo in VENDAS_LAYOUT:
        col = F.substring(F.col("value"), inicio, tamanho).alias(campo)
        if tipo == "int":
            col = col.cast("int")
        elif tipo == "float":
            col = (col.cast("float") / 100).cast("decimal(10,2)")
        elif tipo == "date":
            col = F.to_date(col, "yyyyMMdd")
        colunas.append(col.alias(campo))

    df_transformado = df_raw.select(*colunas)

    colunas_finais = [F.col(field.name).cast(field.dataType) for field in VENDAS_SCHEMA]

    return df_transformado.select(*colunas_finais)


def calcular_resumo_clientes(
    df_vendas: DataFrame, df_clientes: DataFrame, por_data: bool = False
) -> DataFrame:
    """
    Realiza o join e calcula métricas por cliente.
    Se por_data=True, agrupa também pela data da venda.
    """

    cols_agrupamento = ["cliente_id"]
    if por_data:
        cols_agrupamento.append("data_venda")

    df_agg = df_vendas.groupBy(*cols_agrupamento).agg(
        F.sum("valor").alias("total_vendas"),
        F.count("venda_id").alias("quantidade_vendas"),
    )

    df_agg = df_agg.withColumn(
        "ticket_medio", F.round(F.col("total_vendas") / F.col("quantidade_vendas"), 2)
    )

    resultado = df_clientes.join(df_agg, on="cliente_id", how="inner")

    cols_finais = [
        F.col("cliente_id"),
        F.col("nome"),
        F.col("total_vendas").cast("decimal(10,2)"),
        F.col("quantidade_vendas"),
        F.col("ticket_medio").cast("decimal(10,2)"),
    ]

    if por_data:
        cols_finais.append(F.col("data_venda"))

    return resultado.select(*cols_finais)


def calcular_balanco_produtos(
    df_vendas: DataFrame, por_data: bool = False
) -> DataFrame:
    """
    Gera o relatório financeiro por produto.
    Se por_data=True, agrupa também pela data da venda.
    """
    cols_agrupamento = ["produto_id"]
    if por_data:
        cols_agrupamento.append("data_venda")

    df_prod = df_vendas.groupBy(*cols_agrupamento).agg(
        F.sum("valor").alias("total_vendas_produto"),
        F.count("venda_id").alias("quantidade_vendas_produto"),
    )

    df_prod = df_prod.withColumn(
        "ticket_medio_produto",
        F.round(
            F.col("total_vendas_produto") / F.col("quantidade_vendas_produto"), 2
        ).cast("decimal(10,2)"),
    )

    cols_finais = [
        F.col("produto_id"),
        F.col("total_vendas_produto").cast("decimal(10,2)"),
        F.col("quantidade_vendas_produto"),
        F.col("ticket_medio_produto").cast("decimal(10,2)"),
    ]

    if por_data:
        cols_finais.append(F.col("data_venda"))

    return df_prod.select(*cols_finais)
