# Simple Sales – Odoo 19

## Descripción

**Simple Sales** es un módulo personalizado de ventas para **Odoo 19**. Gestiona
pedidos de venta mediante los modelos propios `simple.sale.order` y
`simple.sale.order.line`, sin usar el modelo estándar `sale.order` ni depender de
`sale_management`.

El proyecto incluye un entorno de desarrollo con Odoo 19 y PostgreSQL en
contenedores, preparado para editar, recargar y depurar desde VS Code.

## Puesta en marcha

```bash
cp .env.example .env   # cambia las contraseñas locales antes de arrancar
make up                # construye la imagen y arranca Odoo + PostgreSQL
```

Abre **http://localhost:8062** (el depurador remoto escucha en el puerto
`5678`). En el primer arranque Odoo mostrará el selector de bases de datos:
crea una con el nombre indicado en `ODOO_DB` (`odoo_dev` por defecto) e instala
**Simple Sales** desde **Apps**. También puedes inicializarla directamente con
`make install MOD=simple_sales`, que crea la BD si no existe.

## Tecnologías utilizadas

- **Odoo 19** (Python 3) — framework ORM, vistas XML y motor de impuestos
  `account.tax.compute_all()`.
- **PostgreSQL 16** — base de datos.
- **Docker Engine + Docker Compose v2** — entorno de desarrollo.
- **XML** — vistas, acción y menú del módulo.
- **Módulos Odoo**: `base`, `product` y `account` (para `product.taxes_id` y
  `account.tax`). No se usa `sale_management`.

## Estructura del módulo

```text
odoo2/
├── custom_addons/                  # addons_path de Odoo
│   └── simple_sales/
│       ├── __init__.py
│       ├── __manifest__.py         # versión 19.0.1.1.0, depends: base, product, account
│       ├── models/
│       │   ├── __init__.py
│       │   ├── sales_order.py      # simple.sale.order
│       │   └── sales_order_line.py # simple.sale.order.line + impuestos
│       ├── views/
│       │   └── sale_order_views.xml
│       ├── data/
│       │   └── sequence_data.xml   # secuencia SOxxxxx
│       ├── security/
│       │   └── ir.model.access.csv
│       └── tests/
│           ├── __init__.py
│           └── test_taxes.py       # pruebas de impuestos automáticos
├── addons/biblioteca/              # módulo de ejemplo del entorno
├── config/odoo.conf
├── .env.example                    # plantilla de credenciales -> copiar a .env
├── .devcontainer/devcontainer.json # apertura del proyecto desde VS Code
├── docker-compose.yml              # Odoo 8062, debugpy 5678, PostgreSQL 16
├── Dockerfile
└── Makefile                        # up, restart, recreate, install, update, test...
```

## Funcionalidades implementadas

- Creación de pedidos de venta.
- Generación automática de referencias.
- Selección de clientes y productos.
- Autocompletado del precio de venta.
- Cálculo automático de subtotales y totales.
- Gestión de estados: Draft, Quotation, Confirmed y Cancelled.
- Botones para cambiar los estados de los pedidos.
- Validación de pedidos sin productos al enviar la cotización.
- Validación de cantidades mayores que cero.
- Bloqueo de edición según el estado del pedido.
- Aplicación automática de impuestos configurados en los productos.

### Detalle de los impuestos automáticos

Al seleccionar un producto en una línea del pedido:

- Se copian sus impuestos de venta (`product.taxes_id`, filtrados por compañía)
  al campo `tax_ids` de la línea.
- Los importes se calculan con `account.tax.compute_all()`, el mecanismo
  estándar de Odoo 19, respetando impuestos excluidos/incluidos en el precio,
  grupos de impuestos, impuestos fijos y porcentuales, y el redondeo de la
  compañía.
- La línea muestra `subtotal` (base), `tax_amount` (impuesto) y `amount_total`
  (total con impuestos).
- El pedido muestra `amount_untaxed`, `amount_tax` y `amount_total`.
- Todo se recalcula al cambiar producto, cantidad o precio, y funciona con
  productos sin impuestos o con impuestos distintos en el mismo pedido.

Ejemplo verificado con el producto `papitas` (precio 1.00, impuesto 15 %):

| Concepto | Importe |
| --- | --- |
| Subtotal (65 × 1.00) | $65.00 |
| Impuesto (15 %) | $9.75 |
| Total | $74.75 |

## Progreso actual del desarrollo

- Módulo `simple_sales` instalado y actualizado en la base `odoo_dev`.
- Manifest en versión `19.0.1.1.0` con dependencia añadida de `account`.
- Impuestos automáticos implementados y cubiertos por 5 pruebas
  (`custom_addons/simple_sales/tests/test_taxes.py`): todas pasan con
  `make test MOD=simple_sales`.
- Sin descuentos y sin integración con `sale_management`.
- Modelo personalizado `simple.sale.order` conservado; estados, botones,
  validaciones y referencias automáticas sin cambios funcionales.

## Credenciales locales

Antes de arrancar el entorno por primera vez, copia `.env.example` como `.env`
y reemplaza los valores de contraseña por otros seguros y distintos. Docker
Compose carga las credenciales de PostgreSQL, la contraseña maestra de Odoo y,
si usas el perfil `tools`, la contraseña de pgAdmin desde ese archivo. `.env`
y los archivos `.env.*` están excluidos de Git (salvo `.env.example`); no
publiques ni compartas los valores locales.

## Instrucciones para actualizar el módulo

Tras modificar archivos del módulo:

```bash
# Cambios en archivos .py: reiniciar Odoo
make restart

# Cambios en campos, vistas XML o manifest: actualizar el módulo
make update MOD=simple_sales

# Ejecutar las pruebas de impuestos
make test MOD=simple_sales
```

Para una instalación limpia desde cero:

```bash
make install MOD=simple_sales
```

También puedes actualizar desde la interfaz: **Apps → Simple Sales → Actualizar**.
La dependencia `account` se instala automáticamente durante la actualización.
Recuerda subir la versión del `__manifest__.py` cuando publiques cambios.

## Verificación manual de impuestos

1. Entra en **http://localhost:8062** y abre **Simple Sales → Sales Orders**.
2. Crea un pedido y añade una línea con `papitas`, cantidad `65`, precio `1.00`.
3. Comprueba en la línea: impuesto `15%`, subtotal `65.00`, impuesto `9.75`,
   total `74.75`.
4. Cambia la cantidad o el precio y verifica que los importes se recalculan.
5. Prueba también un producto sin impuestos y otro con un impuesto distinto.

## Próximas funcionalidades previstas

- Descuentos por línea de producto. **(pendiente)**
- Mejoras adicionales en la gestión de ventas. **(pendiente)**

> Si Odoo muestra el selector para crear una base de datos pero `odoo_dev` ya
> existe, revisa `make logs`: suele ser un contenedor arrancado con credenciales
> de PostgreSQL antiguas. Ejecuta `make recreate` (no `make restart`, que sólo
> reinicia el proceso y no aplica cambios de `.env`).

## Comandos útiles del entorno

```bash
make up                         # levantar Odoo + PostgreSQL
make logs                       # ver logs de Odoo
make down                       # parar contenedores (conserva datos)
make restart                    # reiniciar Odoo tras cambiar .py
make recreate                   # aplicar cambios de .env/docker-compose.yml (conserva datos)
make update MOD=simple_sales    # actualizar módulo tras cambiar XML/campos
make test MOD=simple_sales      # ejecutar tests del módulo
make shell                      # shell de Odoo dentro del contenedor
```

> `make reset` ejecuta `docker compose down -v` y borra todos los volúmenes:
> úsalo sólo si quieres empezar completamente de cero.

> Entorno de desarrollo: no usar en producción (modo dev activado y credenciales
> locales en `.env`; la base de datos no usa cifrado en tránsito).
