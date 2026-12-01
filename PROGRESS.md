# PROGRESS
## Estado actual
- Paso en curso: 2. Grupos de seguridad (usuario / gerente)
- Último paso completado: 1. Chatter y seguimiento (mail.thread)
- Último commit: 26e3cce feat(simple_sales): add line discount support
## Plan (marca [x] lo completado)
- [x] 1. Chatter y seguimiento (mail.thread)
- [ ] 2. Grupos de seguridad (usuario / gerente)
- [ ] 3. Filtros, agrupaciones y vista kanban
- [ ] 4. Reporte PDF de la cotización (QWeb)
- [ ] 5. Generar factura (account.move) desde pedido confirmado
- [ ] 6. Formulario web público "Solicitar cotización"
- [ ] 7. GitHub Action que ejecute los tests
## Decisiones tomadas
- Se conservan los modelos propios `simple.sale.order` / `.line` y no se introducen `sale.order` ni `sale_management`: es la base del proyecto.
- Se mantiene el motor fiscal de Odoo 19 (`account.tax` + base line) para impuestos y descuentos: evita duplicar cálculos ya probados por 16 tests.
- Se usa sintaxis de vistas de Odoo 19 (`invisible`, `readonly`, `required`) y se verificará en el código fuente del contenedor cualquier API dudosa.
- Se trabaja un solo paso por commit, con `make update MOD=simple_sales` y `make test MOD=simple_sales` en verde antes de avanzar.
- El chatter usa `mail.thread` + `mail.activity.mixin`: da historial, notas y actividades sin crear modelos propios.
- En tests, `self.env.flush_all()` y `self.cr.flush()` fuerzan los mensajes de seguimiento porque Odoo 19 los genera en hooks `precommit`.
- Tras crear un `mail.thread`, hay que hacer flush antes de escribir: la creación descarta el seguimiento pendiente para evitar mensajes temporales.
## Archivos modificados por paso
- Paso 0: PROGRESS.md
- Paso 1: custom_addons/simple_sales/__manifest__.py, custom_addons/simple_sales/models/sales_order.py, custom_addons/simple_sales/views/sale_order_views.xml, custom_addons/simple_sales/tests/test_chatter.py, custom_addons/simple_sales/tests/__init__.py, README.md, PROGRESS.md
## Problemas pendientes / notas
- Ninguno de momento; `make update` y `make test MOD=simple_sales` pasan con 19/19 tests.
## Cómo retomar
- `cp .env.example .env` (solo si aún no existe; ajustar contraseñas locales).
- `make up`
- `make update MOD=simple_sales`
- `make test MOD=simple_sales`
- `git status --short --branch` para comprobar el estado del repo.
