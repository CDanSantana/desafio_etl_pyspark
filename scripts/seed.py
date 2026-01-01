import csv
import random
import os
from faker import Faker

BASE_PATH = os.getenv("DATA_PATH", "data")
OUTPUT_DIR = os.path.join(BASE_PATH, "input")

NUM_CLIENTES = 100
NUM_VENDAS = 1000

FAKE = Faker("pt_BR")


def garantir_diretorio():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)


def gerar_clientes():
    print(f"* Gerando {NUM_CLIENTES} clientes...")
    arquivo = os.path.join(OUTPUT_DIR, "clientes.csv")

    with open(arquivo, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["cliente_id", "nome", "data_nascimento"])

        for i in range(1, NUM_CLIENTES + 1):
            nome = FAKE.name()
            nasc = FAKE.date_of_birth(minimum_age=18, maximum_age=65).strftime(
                "%Y-%m-%d"
            )
            writer.writerow([i, nome, nasc])

    print(f"  ... {arquivo} gerado.")


def gerar_vendas_posicional():
    print(f"* Gerando {NUM_VENDAS} vendas...")
    arquivo = os.path.join(OUTPUT_DIR, "vendas.txt")

    with open(arquivo, "w", encoding="utf-8") as f:
        for i in range(1, NUM_VENDAS + 1):
            venda_id = i
            cliente_id = random.randint(1, NUM_CLIENTES)
            produto_id = random.randint(100, 110)

            valor_float = round(random.uniform(10.0, 500.0), 2)
            valor_int = int(valor_float * 100)

            data_venda = FAKE.date_between(start_date="-1y", end_date="today").strftime(
                "%Y%m%d"
            )

            linha = (
                f"{venda_id:05d}"
                f"{cliente_id:05d}"
                f"{produto_id:05d}"
                f"{valor_int:08d}"
                f"{data_venda}"
            )

            f.write(linha + "\n")

    print(f"  ... {arquivo} gerado.")


if __name__ == "__main__":
    garantir_diretorio()
    gerar_clientes()
    gerar_vendas_posicional()
    print("* Dados de teste gerados com sucesso!")
