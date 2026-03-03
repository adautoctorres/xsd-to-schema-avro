PYTHON := .venv/bin/python
PIP := .venv/bin/pip
AVRO_FILE ?= output/proc4.avro

.PHONY: help venv install run run-snappy run-null test preview all clean

help:
	@echo "Targets disponíveis:"
	@echo "  make install      - cria .venv e instala dependências"
	@echo "  make run          - executa pipeline com codec deflate"
	@echo "  make run-snappy   - executa pipeline com codec snappy"
	@echo "  make run-null     - executa pipeline sem compressão"
	@echo "  make test         - executa testes"
	@echo "  make preview      - mostra schema e 1o registro de um .avro"
	@echo "                     uso: make preview AVRO_FILE=output/proc2.avro"
	@echo "  make all          - install + test + run"
	@echo "  make clean        - remove artefatos gerados"

venv:
	python3 -m venv .venv

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	$(PYTHON) -m app.cli

run-snappy:
	$(PYTHON) -m app.cli --codec snappy

run-null:
	$(PYTHON) -m app.cli --codec null

test:
	$(PYTHON) -m pytest -q

preview:
	$(PYTHON) -c "from fastavro import reader; p='$(AVRO_FILE)'; f=open(p,'rb'); r=reader(f); print('Arquivo:', p); print('Codec:', r.codec); print('Schema name:', r.writer_schema.get('name')); print('Primeiro registro:', next(iter(r), None)); f.close()"

all: install test run

clean:
	rm -rf schemas output .pytest_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
