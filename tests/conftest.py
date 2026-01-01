import pytest
from pyspark.sql import SparkSession
import os
from configs import settings


@pytest.fixture(scope="session")
def spark():
    os.environ["HOME"] = settings.HOME_DIR
    os.environ["HADOOP_USER_NAME"] = settings.HADOOP_USER_NAME
    spark = (
        SparkSession.builder.master("local[1]")
        .appName(settings.SPARK_APP_NAME)
        .config("spark.sql.shuffle.partitions", settings.TEST_SHUFFLE_PARTITIONS)
        .config("spark.ui.enabled", settings.TEST_UI_ENABLED)
        .getOrCreate()
    )

    yield spark
    spark.stop()
