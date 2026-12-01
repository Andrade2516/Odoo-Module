# Simple Sales — Odoo 19

> Módulo de ventas simple construido con modelos propios: `simple.sale.order` y `simple.sale.order.line`.
> Proyecto de aprendizaje para practicar ORM, flujo de estados y cálculo de impuestos sin depender de `sale_management`.
> Incluye descuentos por línea y un entorno Docker listo para editar, recargar y depurar.

| Lista de pedidos | Formulario con líneas |
| --- | --- |
| ![Lista de pedidos](docs/screenshots/01-lista-pedidos.png) | ![Formulario de pedido con líneas](docs/screenshots/02-formulario-lineas.png) |

![Base, impuestos y total calculados tras aplicar descuentos](docs/screenshots/03-totales-descuento.png)

## Qué hace

- Pedidos propios con referencia automática `SOxxxxx` y selección de cliente.
- Líneas con producto, cantidad, precio autocompletado e impuestos del producto.
- Descuento porcentual independiente en cada línea (0 % - 100 %).
- Cálculo de base imponible, impuesto y total en la línea y en el pedido.
- Estados `Draft → Quotation → Confirmed → Cancelled`, con botones y `Reset to Draft`.
- Validaciones: no se puede enviar una cotización sin líneas, la cantidad debe ser mayor que cero y el descuento debe estar entre 0 y 100.
- Las líneas dejan de ser editables cuando el pedido sale del estado borrador.
- Chatter con historial de cambios, notas y actividades (`mail.thread`).
- No usa `sale.order` ni añade dependencia de `sale_management`.

## Stack

- **Odoo 19** (Python 3) — ORM, vistas XML y motor fiscal `account.tax`.
- **PostgreSQL 16** — base de datos.
- **Docker Engine + Docker Compose v2** — entorno de desarrollo.
- **Dependencias del módulo**: `base`, `product`, `account` y `mail`.
- **Debugpy + VS Code Dev Container** — depuración remota en el puerto `5678`.

## Cómo arrancarlo

```bash
cp .env.example .env                    # cambia las contraseñas locales
make up                                 # Odoo + PostgreSQL en contenedores
make install MOD=simple_sales           # crea la BD odoo_dev e instala el módulo
make test MOD=simple_sales              # ejecuta las 19 pruebas del módulo
```

Abre **http://localhost:8062** y entra en **Simple Sales → Sales Orders**.
`make install` crea la base indicada en `ODOO_DB` (`odoo_dev` por defecto) si todavía no existe.
Tras cambiar `.py`, usa `make restart`; tras cambiar XML/campos, `make update MOD=simple_sales`.

## Cómo se calculan impuestos y descuentos

El descuento se aplica a `precio unitario × cantidad` **antes** de impuestos. La base imponible es el importe ya descontado y sobre esa base el motor fiscal de Odoo 19 (`_prepare_base_line_for_taxes_computation`) calcula los impuestos: excluidos o incluidos en el precio, varios impuestos a la vez y redondeo de la compañía. Los totales del pedido suman las líneas.

Ejemplo: producto A, precio $100, cantidad 2, descuento 10 % e impuesto 15 % excluido del precio.

| Concepto | Importe |
| --- | --- |
| Importe original (2 × $100) | $200.00 |
| Descuento (10 %) | -$20.00 |
| Base imponible | $180.00 |
| Impuesto (15 %) | $27.00 |
| Total de la línea | $207.00 |

Un descuento negativo o mayor del 100 % se rechaza con el mensaje «El descuento debe estar entre 0 % y 100 %». La validación de cantidad y el bloqueo por estado siguen activos.

## Tests

```bash
make test MOD=simple_sales
```

Ejecuta **19 pruebas** (5 de impuestos, 11 de descuentos y 3 de chatter) con **0 fallos y 0 errores**. Cubren: sin descuento, 10 %, descuentos distintos en varias líneas, 100 %, valores negativos y >100 %, impuestos incluidos/excluidos, múltiples impuestos, recálculo al cambiar el descuento, bloqueo de líneas fuera de borrador, conservación de estados y referencias, y el historial del chatter.

Comprobación manual adicional: en el pedido de ejemplo, el producto `papitas` (65 × $1.00, impuesto 15 %) da una base de $65.00 sin descuento; al aplicar 10 % la base baja a $58.50 y el impuesto se calcula sobre esa base.

## Estructura del proyecto

```text
odoo2/
├── custom_addons/simple_sales/     # módulo de este proyecto
│   ├── __manifest__.py             # versión 19.0.1.3.0
│   ├── models/
│   │   ├── sales_order.py          # simple.sale.order y sus totales
│   │   └── sales_order_line.py     # simple.sale.order.line, descuentos e impuestos
│   ├── views/sale_order_views.xml
│   ├── data/sequence_data.xml      # secuencia SOxxxxx
│   ├── security/ir.model.access.csv
│   └── tests/
│       ├── test_taxes.py           # 5 pruebas de impuestos
│       ├── test_discounts.py       # 11 pruebas de descuentos
│       └── test_chatter.py         # 3 pruebas de chatter y seguimiento
├── addons/biblioteca/              # módulo de ejemplo del entorno, no es Simple Sales
├── config/odoo.conf
├── docs/screenshots/               # capturas usadas en este README
├── .devcontainer/ y .vscode/       # configuración para VS Code
├── .env.example                    # plantilla de credenciales
├── docker-compose.yml              # Odoo 8062, debugpy 5678, PostgreSQL 16
├── Dockerfile
├── Makefile                        # up, restart, recreate, install, update, test...
└── LICENSE                         # LGPL-3
```

`addons/biblioteca` es un módulo de práctica del entorno (viene en el repo inicial y está en el `addons_path`); no forma parte de Simple Sales.

## Roadmap

- Descuento global por pedido que se reparta entre las líneas.
- Soporte de listas de precios y posiciones fiscales (`map_tax`).
- Multi-compañía y multimoneda en pedidos e impuestos.
- Reporte PDF del pedido con plantillas QWeb.
- Integración opcional con `sale_management` manteniendo los modelos propios.
- Pruebas de interfaz con Playwright y ejecución en GitHub Actions.

## Problemas frecuentes y licencia

**El navegador pide crear una base de datos pero `odoo_dev` ya existe.** Casi siempre es un contenedor arrancado con credenciales antiguas de PostgreSQL. Revisa `make logs`: verás `fe_sendauth: no password supplied`. Ejecuta `make recreate` para aplicar los cambios de `.env`/`docker-compose.yml`. `make restart` sólo reinicia el proceso y no aplica cambios de entorno.

**`make reset` borra los volúmenes.** Ejecuta `docker compose down -v`; úsalo sólo si quieres empezar de cero. Para reiniciar sin borrar datos, usa `make up` o `make recreate`.

**Licencia.** LGPL-3, la misma familia que Odoo. El texto completo está en `LICENSE` y se declara como `LGPL-3` en `__manifest__.py`.

> Entorno de desarrollo: no usar en producción (modo dev activado, credenciales locales en `.env` y base de datos sin cifrado en tránsito).
