# ARA 1042 · Atlas de Energía Eólica

[English](README.md) · [Português](README.pt-BR.md) · **Español**

![Demostración](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo de ARA 1042">

> Regiones de viento, parques y capacidad en un mapa local: haz clic en una región y lee su ficha de viento.

ARA 1042 mapea datos y lugares de energía eólica: un conjunto fijo de 12
regiones de viento con viento medio, número de parques eólicos, capacidad
instalada, turbinas, factor de capacidad y dirección predominante. Busca
regiones (sin importar los acentos), filtra por viento medio mínimo, ordena
por viento / capacidad / parques / nombre y mira los totales agregados y la
energía anual estimada por región (`MW × factor de capacidad × 8760 h`).

La interfaz web es **trilingüe**: inglés por defecto, con Portugués y
Español a un clic (preferencia guardada en `localStorage`). El héroe es un
mapa de vientos oscuro con acento azul: una cuadrícula clicable de burbujas
de regiones sobre un campo de viento animado; al hacer clic en una región
se abre su ficha.

> ⚠️ **Límites honestos:** cada región, valor de viento y capacidad de este
> agente son **datos ficticios de demostración**. Esto **no es un atlas
> eólico oficial** y no debe usarse para elegir la ubicación de turbinas,
> invertir ni tomar decisiones de ingeniería. Para datos reales, consulta el
> atlas eólico oficial del organismo meteorológico / de energía de tu país.

![Captura de la interfaz](assets/print.png)

![Viento medio por región](assets/grafico.svg)

## Cómo ejecutarlo

Requisitos: Python 3.12+ (solo biblioteca estándar, cero dependencias).

```sh
./bin/ara1042 demo                      # demo offline determinista (JSON)
./bin/ara1042 mapear exemplo/consulta.json
./bin/ara1042 mapear --busca serra --vento-min 7 --ordenar capacidad
./bin/ara1042 grafico assets/grafico.svg
./bin/ara1042 serve                     # http://127.0.0.1:10420 (EN/PT/ES)
./bin/ara1042 --version
```

`demo` y `mapear` aceptan `--lang en|pt|es` para el aviso de datos.
O con Make: `make demo`, `make serve`, `make test`, `make check`.

## Salida real de la demo

`./bin/ara1042 demo` filtra las regiones con viento medio ≥ 8,0 m/s,
ordenadas por viento. Resumen real de la ejecución:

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

Región en la cima: **Ponta do Farol** — viento medio de 10,2 m/s, 17 parques
eólicos, 2.310 MW, 505 turbinas, factor de capacidad del 49 %,
≈ 9.915,4 GWh/año estimados.

La consulta de ejemplo en [`exemplo/consulta.json`](exemplo/consulta.json)
es `{"busca": "", "vento_min": 8.0, "ordenar": "vento"}`; las opciones de la
CLI la sobrescriben.

## API (solo local)

| Ruta | Descripción |
|---|---|
| `GET /` | Interfaz web trilingüe (EN por defecto, PT, ES) |
| `GET /api/health` | `{"ok": true, "agente": "ara1042", "porta": 10420}` |
| `GET /api/demo` | Resultado determinista de la demo en JSON |
| `POST /api/mapear` | Cuerpo `{"busca": "", "vento_min": 8.0, "ordenar": "vento"}` → regiones + resumen |

Las consultas inválidas devuelven HTTP 400 con `{"erro": "..."}`.

## Pruebas

```sh
make check   # pruebas unitarias + demo + consulta de ejemplo + diff del gráfico byte a byte
```

Las pruebas cubren el núcleo (búsqueda, filtro, clasificación, cuentas del
resumen, clases de viento, estimación de energía, casos de error,
demo/gráfico deterministas), la API y la página, y los tres idiomas
(conjuntos de claves i18n idénticos en EN/PT/ES, selector de idioma +
`localStorage` y los tres README enlazados entre sí).

## Privacidad

Local y privado por diseño: el servidor escucha solo en `127.0.0.1:10420`,
sin red externa, sin CDN y sin telemetría. Tus búsquedas nunca salen de tu
máquina.

## Licencia

MIT — Copyright (c) 2026 allyxzs. Consulta [LICENSE](LICENSE).
