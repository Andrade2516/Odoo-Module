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
- **Módulos Odoo**: `base`, `product`, `account` (para `product.taxes_id` y
  `account.tax`) y `mail` (chatter, seguimiento y actividades). No se usa
  `sale_management`.

## Estructura del módulo

```text
odoo2/
├── custom_addons/                  # addons_path de Odoo
│   └── simple_sales/
│       ├── __init__.py
│       ├── __manifest__.py         # versión 19.0.1.3.0, depends: base, product, account, mail
│       ├── models/
│       │   ├── __init__.py
│       │   ├── sales_order.py      # simple.sale.order + mail.thread
│       │   └── sales_order_line.py # simple.sale.order.line + impuestos
│       ├── views/
│       │   └── sale_order_views.xml # formulario con <chatter/>
│       ├── data/
│       │   └── sequence_data.xml   # secuencia SOxxxxx
│       ├── security/
│       │   └── ir.model.access.csv
│       └── tests/
│           ├── __init__.py
│           ├── test_taxes.py       # pruebas de impuestos automáticos
│           ├── test_discounts.py   # pruebas de descuentos por línea
│           └── test_chatter.py     # pruebas de seguimiento y actividades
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
- Descuentos porcentuales independientes por línea (0 % - 100 %).
- Chatter con notas y actividades: se registran cambios de cliente, estado y total.

### Detalle de los impuestos automáticos

Al seleccionar un producto en una línea del pedido:

- Se copian sus impuestos de venta (`product.taxes_id`, filtrados por compañía)
  al campo `tax_ids` de la línea.
- Los importes se calculan con la *base line* fiscal de `account.tax`
  (`_prepare_base_line_for_taxes_computation`), mecanismo estándar de Odoo 19
  que también acepta el descuento de la línea, respetando impuestos
  excluidos/incluidos en el precio, grupos de impuestos, impuestos fijos y
  porcentuales, y el redondeo de la compañía.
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

## Descuentos porcentuales por línea

**Completado.** Cada línea del pedido tiene su propio campo `Discount (%)`,
editable mientras el pedido está en borrador, igual que el resto de la línea.

### Cómo se utiliza

1. En **Simple Sales → Sales Orders**, crea o abre un pedido en borrador.
2. En la pestaña **Order Lines**, introduce el porcentaje en la columna
   **Discount (%)** de la línea a bonificar.
3. Los campos `Subtotal`, `Tax` y `Total` se recalculan automáticamente.

### Cómo se calcula

El descuento se aplica a `precio unitario × cantidad` **antes** de calcular los
impuestos. La base imponible es el importe ya descontado y sobre esa base el
motor fiscal de Odoo 19 calcula los impuestos del producto: excluidos o
incluidos en el precio, varios impuestos a la vez y el redondeo de la compañía.
No se asume que todos los impuestos estén excluidos del precio.

El campo admite valores entre `0` y `100`. Un descuento negativo o superior al
100 % se rechaza con el mensaje «El descuento debe estar entre 0 % y 100 %».
La validación de cantidad (> 0) continúa activa y las líneas siguen bloqueadas
cuando el pedido deja de estar en borrador.

### Ejemplo práctico

Impuesto del 15 % excluido del precio, precio unitario $100, cantidad 2 y
descuento del 10 %:

| Concepto | Importe |
| --- | --- |
| Importe original (2 × 100) | $200.00 |
| Descuento (10 %) | -$20.00 |
| Base imponible | $180.00 |
| Impuesto (15 %) | $27.00 |
| Total de la línea | $207.00 |

Con dos líneas con descuentos distintos, cada una calcula su propia base y sus
impuestos, y el pedido suma los importes de ambas.

## Chatter y seguimiento

`simple.sale.order` hereda `mail.thread` y `mail.activity.mixin`, por lo que el
formulario muestra el chatter al final de la pestaña: permite escribir notas,
programar actividades y consultar el historial del pedido. Los campos
`Customer`, `Status` y `Total` tienen `tracking=True`, así que cada cambio se
guarda como un mensaje con el valor anterior y el nuevo. Los mensajes se crean
al confirmar la transacción (hooks `precommit` de Odoo 19); en las pruebas se
fuerza con `self.env.flush_all()` y `self.cr.flush()`.

## Progreso actual del desarrollo

- Módulo `simple_sales` instalado y actualizado en la base `odoo_dev`.
- Manifest en versión `19.0.1.3.0` con dependencias `account` y `mail`.
- Impuestos automáticos implementados y cubiertos por 5 pruebas
  (`custom_addons/simple_sales/tests/test_taxes.py`).
- Descuentos por línea implementados y cubiertos por 11 pruebas
  (`custom_addons/simple_sales/tests/test_discounts.py`), incluyendo impuestos
  incluidos/excluidos, múltiples impuestos y validaciones. Las 16 pruebas del
  módulo quedan cubiertas.
- Chatter y seguimiento implementados y cubiertos por 3 pruebas
  (`custom_addons/simple_sales/tests/test_chatter.py`). En total 19 pruebas
  pasan con `make test MOD=simple_sales`.
- Sin integración con `sale_management`.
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

# Ejecutar las pruebas del módulo (impuestos y descuentos)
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
6. Introduce un descuento del 10 % en esa línea: la base imponible debe bajar a
   `58.50` y el impuesto debe calcularse sobre esa base (no sobre `65.00`).
   Consulta la sección de descuentos para el ejemplo completo con $100.

## Próximas funcionalidades previstas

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
