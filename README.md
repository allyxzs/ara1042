# ARA 1042 · Wind Energy Atlas

**English** · [Português](README.pt-BR.md) · [Español](README.es.md)

![Demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="ARA 1042 logo">

> Wind regions, farms and capacity on one local map — click a region, read its wind record.

ARA 1042 maps wind-energy data and places: a fixed set of 12 wind regions
with mean wind speed, wind-farm count, installed capacity, turbines,
capacity factor and prevailing direction. Search regions (accent-insensitive),
filter by minimum mean wind, rank by wind / capacity / farms / name, and see
aggregate totals plus an estimated yearly energy per region
(`MW × capacity factor × 8760 h`).

The web interface is **trilingual**: English by default, with Português and
Español one click away (preference saved in `localStorage`). The hero is a
dark, blue-accented wind map — a clickable grid of region bubbles over an
animated wind field; clicking a region opens its record card.

> ⚠️ **Honest limits:** every region, wind figure and capacity in this agent
> is **fictional demonstration data**. This is **not an official wind atlas**
> and must not be used for turbine siting, investment or engineering
> decisions. For real data, consult your national meteorological / energy
> agency's official wind atlas.

![Screenshot](assets/print.png)

![Mean wind by region](assets/grafico.svg)

## Quick start

Requirements: Python 3.12+ (standard library only, zero dependencies).

```sh
./bin/ara1042 demo                      # deterministic offline demo (JSON)
./bin/ara1042 mapear exemplo/consulta.json
./bin/ara1042 mapear --busca serra --vento-min 7 --ordenar capacidade
./bin/ara1042 grafico assets/grafico.svg
./bin/ara1042 serve                     # http://127.0.0.1:10420 (EN/PT/ES)
./bin/ara1042 --version
```

`demo` and `mapear` accept `--lang en|pt|es` for the data notice.
Or with Make: `make demo`, `make serve`, `make test`, `make check`.

## Real demo output

`./bin/ara1042 demo` filters regions with mean wind ≥ 8.0 m/s, ranked by
wind. Actual summary from the run:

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

Top region: **Ponta do Farol** — 10.2 m/s mean wind, 17 wind farms,
2,310 MW, 505 turbines, 49% capacity factor, ≈ 9,915.4 GWh/year estimated.

The example query in [`exemplo/consulta.json`](exemplo/consulta.json) is
`{"busca": "", "vento_min": 8.0, "ordenar": "vento"}`; CLI flags override it.

## API (local only)

| Route | Description |
|---|---|
| `GET /` | Trilingual web UI (EN default, PT, ES) |
| `GET /api/health` | `{"ok": true, "agente": "ara1042", "porta": 10420}` |
| `GET /api/demo` | Deterministic demo result as JSON |
| `POST /api/mapear` | Body `{"busca": "", "vento_min": 8.0, "ordenar": "vento"}` → regions + summary |

Invalid queries return HTTP 400 with `{"erro": "..."}`.

## Tests

```sh
make check   # unit tests + demo + example query + chart byte-for-byte diff
```

Tests cover the core (search, filter, ranking, summary math, wind classes,
energy estimate, error cases, deterministic demo/chart), the API and page,
and the three languages (identical i18n key sets in EN/PT/ES, language
selector + `localStorage`, and the three READMEs cross-linked).

## Privacy

Local and private by design: the server binds only to `127.0.0.1:10420`,
there is no external network, no CDN and no telemetry. Your searches never
leave your machine.

## License

MIT — Copyright (c) 2026 allyxzs. See [LICENSE](LICENSE).
