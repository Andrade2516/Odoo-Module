=====================================
Biblioteca — mi primer módulo Odoo 19
=====================================

Estructura
==========

biblioteca/
├── __init__.py                 # importa los submódulos Python
├── __manifest__.py             # metadatos y archivos a cargar
├── models/
│   ├── __init__.py
│   └── libro.py                # modelo biblioteca.libro
├── views/
│   └── libro_views.xml         # list, form, search, action y menús
├── security/
│   └── ir.model.access.csv     # permisos por grupo
├── data/
│   └── libro_data.xml          # datos cargados siempre
├── demo/
│   └── libro_demo.xml          # datos de demostración
└── tests/
    ├── __init__.py
    └── test_libro.py

Conceptos que practicarás
======================

* ``models.Model`` y ``_name`` -> tabla + clase Python.
* ``fields.Char``, ``Integer``, ``Float``, ``Date``, ``Boolean``, ``Selection``,
  ``Text`` y ``Many2one``.
* Campo calculado con ``compute`` + ``@api.depends`` + ``store=True``.
* Restricciones con ``@api.constrains`` y ``ValidationError``.
* Vistas ``<list>``, ``<form>`` y ``<search>`` (en Odoo 19 ya no es ``<tree>``).
* Condiciones directas ``invisible="..."`` (ya no se usa ``attrs``).
* ``ir.actions.act_window`` + ``menuitem``.
* Control de acceso con ``ir.model.access.csv``.
* Tests con ``TransactionCase``.

Instalación
===========

::

    make install MOD=biblioteca

Actualización tras cambiar el código
====================================

::

    make update MOD=biblioteca
    # o, si cambiaste un .py y no quieres esperar al reload:
    make restart

Ejecutar los tests
==================

::

    make test MOD=biblioteca
