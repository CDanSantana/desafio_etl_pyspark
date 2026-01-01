import os
from dotenv import load_dotenv

load_dotenv()

HOME_DIR = os.getenv("HOME", "/tmp")

HADOOP_USER_NAME = os.getenv("HADOOP_USER_NAME", "spark_user")

SPARK_APP_NAME = os.getenv("SPARK_APP_NAME", "ETL Challenge")
SPARK_MASTER = os.getenv("SPARK_MASTER", "local[*]") # Usa todos os cores por padrão
SPARK_LOG_LEVEL = os.getenv("SPARK_LOG_LEVEL", "WARN")

TEST_SHUFFLE_PARTITIONS = os.getenv("SPARK_SHUFFLE_PARTITIONS", "1")
TEST_UI_ENABLED = os.getenv("SPARK_UI_ENABLED", "false")