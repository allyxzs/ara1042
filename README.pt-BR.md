# ARA 1042 · Atlas de Energia Eólica

[English](README.md) · **Português** · [Español](README.es.md)

![Demonstração](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 1042">

> Regiões de vento, parques e capacidade num mapa local — clique numa região e leia a ficha de vento dela.

O ARA 1042 mapeia dados e lugares de energia eólica: um conjunto fixo de 12
regiões de vento com vento médio, número de parques eólicos, capacidade
instalada, turbinas, fator de capacidade e direção predominante. Busque
regiões (sem se importar com acentos), filtre por vento médio mínimo,
ordene por vento / capacidade / parques / nome e veja os totais agregados e
a energia anual estimada por região (`MW × fator de capacidade × 8760 h`).

A interface web é **trilíngue**: inglês por padrão, com Português e Español
a um clique (preferência salva no `localStorage`). O herói é um mapa de
ventos escuro com acento azul — uma grade clicável de bolhas de regiões
sobre um campo de vento animado; clicar numa região abre a ficha dela.

> ⚠️ **Limites honestos:** toda região, valor de vento e capacidade neste
> agente são **dados fictícios de demonstração**. Isto **não é um atlas
> eólico oficial** e não deve ser usado para escolha de local de turbinas,
> investimento ou decisões de engenharia. Para dados reais, consulte o
> atlas eólico oficial do órgão meteorológico / de energia do seu país.

![Print da interface](assets/print.png)

![Vento médio por região](assets/grafico.svg)

## Como rodar

Requisitos: Python 3.12+ (só biblioteca padrão, zero dependências).

```sh
./bin/ara1042 demo                      # demo offline determinística (JSON)
./bin/ara1042 mapear exemplo/consulta.json
./bin/ara1042 mapear --busca serra --vento-min 7 --ordenar capacidade
./bin/ara1042 grafico assets/grafico.svg
./bin/ara1042 serve                     # http://127.0.0.1:10420 (EN/PT/ES)
./bin/ara1042 --version
```

`demo` e `mapear` aceitam `--lang en|pt|es` para o aviso de dados.
Ou com Make: `make demo`, `make serve`, `make test`, `make check`.

## Saída real da demo

`./bin/ara1042 demo` filtra as regiões com vento médio ≥ 8,0 m/s, ordenadas
por vento. Resumo real da execução:

```json
"resumo": {
  "regioes": 7,
  "parques": 80,
  "capacidade_mw": 10350,
  "turbinas": 2356,
  "vento_medio_ms": 9.19,
  "energia_anual_gwh": 41101.9,
  "melhor_regiao": "Ponta do Farol"
}
```

Região no topo: **Ponta do Farol** — vento médio de 10,2 m/s, 17 parques
eólicos, 2.310 MW, 505 turbinas, fator de capacidade de 49%,
≈ 9.915,4 GWh/ano estimados.

A consulta de exemplo em [`exemplo/consulta.json`](exemplo/consulta.json) é
`{"busca": "", "vento_min": 8.0, "ordenar": "vento"}`; as flags da CLI a
sobrescrevem.

## API (só local)

| Rota | Descrição |
|---|---|
| `GET /` | Interface web trilíngue (EN padrão, PT, ES) |
| `GET /api/health` | `{"ok": true, "agente": "ara1042", "porta": 10420}` |
| `GET /api/demo` | Resultado determinístico da demo em JSON |
| `POST /api/mapear` | Corpo `{"busca": "", "vento_min": 8.0, "ordenar": "vento"}` → regiões + resumo |

Consultas inválidas retornam HTTP 400 com `{"erro": "..."}`.

## Testes

```sh
make check   # testes unitários + demo + consulta de exemplo + diff do gráfico byte a byte
```

Os testes cobrem o núcleo (busca, filtro, ranking, contas do resumo,
classes de vento, estimativa de energia, casos de erro, demo/gráfico
determinísticos), a API e a página, e os três idiomas (conjuntos de chaves
i18n idênticos em EN/PT/ES, seletor de idioma + `localStorage` e os três
READMEs linkados entre si).

## Privacidade

Local e privado por desenho: o servidor escuta só em `127.0.0.1:10420`, sem
rede externa, sem CDN e sem telemetria. Suas buscas nunca saem da sua
máquina.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
