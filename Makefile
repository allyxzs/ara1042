.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara1042 demo

grafico:
	./bin/ara1042 grafico assets/grafico.svg

serve:
	./bin/ara1042 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara1042 demo > /dev/null
	./bin/ara1042 mapear exemplo/consulta.json > /dev/null
	./bin/ara1042 grafico /tmp/grafico-1042.svg
	diff assets/grafico.svg /tmp/grafico-1042.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
