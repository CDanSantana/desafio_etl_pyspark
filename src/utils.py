from pyspark.sql import SparkSession
import os
import sys
from configs import settings


def get_spark_session(app_name: str = "ETL Challenge") -> SparkSession:
    os.environ["HOME"] = settings.HOME_DIR
    os.environ["HADOOP_USER_NAME"] = settings.HADOOP_USER_NAME
    os.environ["JAVA_TOOL_OPTIONS"] = (
        f"-Duser.home={settings.HOME_DIR} -Duser.name={settings.HADOOP_USER_NAME}"
    )
    final_app_name = app_name or settings.SPARK_APP_NAME
    return (
        SparkSession.builder.appName(final_app_name)
        .master(settings.SPARK_MASTER)
        .config("spark.driver.memory", "1g")
        .config("spark.jars.ivy", "/tmp/.ivy2")
        .config("spark.hadoop.fs.native.lib", "false")
        .getOrCreate()
    )
