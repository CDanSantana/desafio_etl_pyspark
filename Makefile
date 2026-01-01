JOB_CONTAINER=cdsc-spark-job-submitter
DOCKER_COMPOSE=docker compose

.PHONY: help
help:
	@echo "Itaú Challenge using pyspark made by Carlos Daniel <cdansantana@gmail.com>"

.PHONY: run
run: dirs
	@cd docker && $(DOCKER_COMPOSE) -f docker-compose.yml up -d

.PHONY: stop
stop:
	@cd docker && $(DOCKER_COMPOSE) -f docker-compose.yml down

.PHONY: seed
seed: dirs
	@docker exec -it $(JOB_CONTAINER) python scripts/seed.py

.PHONY: etl
etl:
	@docker exec -e HOME=/tmp -it $(JOB_CONTAINER) python jobs/main.py \
		--clientes /opt/bitnami/spark/data/input/clientes.csv \
		--vendas /opt/bitnami/spark/data/input/vendas.txt \
		--output /opt/bitnami/spark/data/output

.PHONY: clean
clean:
	@rm -rf data/input/* data/output/*
	@docker image rm cdsc-docker-spark-job:latest

.PHONY: dirs
dirs:
	@mkdir -p data
	@mkdir -p data/input
	@mkdir -p data/output
	@chmod -R 777 data

.PHONY: test
test:
	@echo "Rodando testes unitários..."
	@docker exec -e HOME=/tmp -it $(JOB_CONTAINER) pytest -vv -p no:cacheprovider tests/
