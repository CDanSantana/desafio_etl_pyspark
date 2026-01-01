from pyspark.sql.types import (
    StructType,
    StructField,
    IntegerType,
    StringType,
    DateType,
    DecimalType,
)


VENDAS_SCHEMA = StructType(
    [
        StructField("venda_id", IntegerType(), True),
        StructField("cliente_id", IntegerType(), True),
        StructField("produto_id", IntegerType(), True),
        StructField("valor", DecimalType(10, 2), True),
        StructField("data_venda", DateType(), True),
    ]
)

CLIENTES_SCHEMA = StructType(
    [
        StructField("cliente_id", IntegerType(), True),
        StructField("nome", StringType(), True),
        StructField(
            "data_nascimento", StringType(), True
        ),
    ]
)


VENDAS_LAYOUT = [
    ("venda_id", 1, 5, "int"),
    ("cliente_id", 6, 5, "int"),
    ("produto_id", 11, 5, "int"),
    ("valor", 16, 8, "float"),
    ("data_venda", 24, 8, "date"),
]
