FROM bitnamilegacy/spark:3.5

USER root

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN echo "spark_user:x:1001:1001::/home/spark:/bin/bash" >> /etc/passwd

USER 1001