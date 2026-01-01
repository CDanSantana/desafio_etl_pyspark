import os
import argparse
import glob
import shutil
from src.utils import get_spark_session
from src.schemas import CLIENTES_SCHEMA
from src.transformations import (
    process_vendas_fixed_width,
    calcular_resumo_clientes,
    calcular_balanco_produtos,
)
from pyspark.sql.utils import AnalysisException


def run_etl(clientes_path, vendas_path, output_path):
    spark = get_spark_session()

    print("* Iniciando ETL")

    print("  ... Lendo dados...")
    df_clientes = spark.read.csv(clientes_path, header=True, schema=CLIENTES_SCHEMA)

    df_vendas_raw = spark.read.text(vendas_path)

    print("  ... Executando transformações...")

    df_vendas = process_vendas_fixed_width(df_vendas_raw)

    df_vendas.cache()

    print("  ... Calculando resumo de clientes...")

    df_resumo_clientes = calcular_resumo_clientes(df_vendas, df_clientes, False)

    print("  ... Calculando balanço de produtos...")

    df_balanco_produtos = calcular_balanco_produtos(df_vendas, False)

    print(f"  ... Salvando em {output_path}...")
    save_csv(df_resumo_clientes, output_path, "resumo_clientes")
    save_csv(df_balanco_produtos, output_path, "balanco_produtos")

    print("... Calculando resumos diários (Diferencial)...")

    df_clientes_diario = calcular_resumo_clientes(df_vendas, df_clientes, por_data=True)
    df_produtos_diario = calcular_balanco_produtos(df_vendas, por_data=True)

    print(f"... Salvando particionados em {output_path}...")

    save_csv(
        df_clientes_diario,
        output_path,
        "resumo_clientes_diario",
        partition_by="data_venda",
    )
    save_csv(
        df_produtos_diario,
        output_path,
        "balanco_produtos_diario",
        partition_by="data_venda",
    )

    print("* ETL finalizada com sucesso")


def save_csv(spark_df, output_folder, nome_arquivo_final, partition_by=None):
    """
    Salva o dataframe.
    - Se partition_by for None: Gera um único CSV consolidado (requisito padrão).
    - Se partition_by for definido: Gera uma estrutura de pastas particionada (diferencial).
    Em ambos os casos, ajusta permissões (chmod 777) para o host acessar.
    """
    final_path = f"{output_folder}/{nome_arquivo_final}"

    if partition_by:
        print(f"Salvando particionado por '{partition_by}' em: {final_path}")

        spark_df.write.mode("overwrite").partitionBy(partition_by).csv(
            final_path, header=True
        )

        for root, dirs, files in os.walk(final_path):
            os.chmod(root, 0o777)
            for d in dirs:
                os.chmod(os.path.join(root, d), 0o777)
            for f in files:
                os.chmod(os.path.join(root, f), 0o777)
    else:
        print(f"Salvando arquivo consolidado: {final_path}.csv")
        temp_folder = f"{output_folder}/temp_{nome_arquivo_final}"
        spark_df.coalesce(1).write.mode("overwrite").csv(temp_folder, header=True)
        csv_parts = glob.glob(f"{temp_folder}/part-*.csv")
        if csv_parts:
            shutil.move(csv_parts[0], f"{final_path}.csv")
            os.chmod(f"{final_path}.csv", 0o777)
        shutil.rmtree(temp_folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Spark ETL Job")
    parser.add_argument("--clientes", required=True, help="Caminho do CSV de clientes")
    parser.add_argument("--vendas", required=True, help="Caminho do TXT de vendas")
    parser.add_argument("--output", required=True, help="Pasta de saída")

    args = parser.parse_args()

    try:
        run_etl(args.clientes, args.vendas, args.output)
    except AnalysisException as e:
        print(f"\n❌ ERRO DE PROCESSAMENTO SPARK: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"\n❌ ERRO DE ARQUIVO: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERRO INESPERADO: Ocorreu um problema durante a execução.")
        print(f"Detalhes técnicos: {e}")
        sys.exit(1)
