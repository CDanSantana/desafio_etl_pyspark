import pytest
from datetime import date
from decimal import Decimal
from pyspark.sql import Row
from chispa.dataframe_comparer import assert_df_equality

from src.transformations import (
    process_vendas_fixed_width,
    calcular_resumo_clientes,
    calcular_balanco_produtos,
)
from src.schemas import VENDAS_SCHEMA


def test_process_vendas_fixed_width(spark):
    input_data = [Row(value="0000100010005000001505020231225")]
    df_input = spark.createDataFrame(input_data)

    df_resultado = process_vendas_fixed_width(df_input)

    expected_data = [
        Row(
            venda_id=1,
            cliente_id=10,
            produto_id=500,
            valor=Decimal("150.50"),
            data_venda=date(2023, 12, 25),
        )
    ]

    df_expected = spark.createDataFrame(expected_data, schema=VENDAS_SCHEMA)

    assert_df_equality(df_resultado, df_expected, ignore_nullable=True)


def test_calcular_resumo_clientes(spark):
    data_vendas = [
        Row(venda_id=1, cliente_id=1, valor=Decimal("100.00")),
        Row(venda_id=2, cliente_id=1, valor=Decimal("200.00")),
        Row(venda_id=3, cliente_id=3, valor=Decimal("50.00")),
    ]
    df_vendas = spark.createDataFrame(data_vendas)

    data_clientes = [
        Row(cliente_id=1, nome="Dan"),
        Row(cliente_id=2, nome="Natasha"),
    ]
    df_clientes = spark.createDataFrame(data_clientes)

    df_resultado = calcular_resumo_clientes(df_vendas, df_clientes)

    expected_data = [
        Row(
            cliente_id=1,
            nome="Dan",
            total_vendas=Decimal("300.00"),
            quantidade_vendas=2,
            ticket_medio=Decimal("150.00"),
        )
    ]
    df_expected = spark.createDataFrame(expected_data)

    assert_df_equality(
        df_resultado.sort("cliente_id"),
        df_expected.sort("cliente_id"),
        ignore_nullable=True,
    )


def test_calcular_balanco_produtos(spark):
    data_vendas = [
        Row(venda_id=1, produto_id=100, valor=Decimal("10.00")),
        Row(venda_id=2, produto_id=100, valor=Decimal("20.00")),
    ]
    df_vendas = spark.createDataFrame(data_vendas)

    df_resultado = calcular_balanco_produtos(df_vendas)

    expected_data = [
        Row(
            produto_id=100,
            total_vendas_produto=Decimal("30.00"),
            quantidade_vendas_produto=2,
            ticket_medio_produto=Decimal("15.00"),
        )
    ]
    df_expected = spark.createDataFrame(expected_data)

    assert_df_equality(df_resultado, df_expected, ignore_nullable=True)
