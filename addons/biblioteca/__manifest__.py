{
    # El manifest es la "tarjeta de identidad" del módulo: nombre, versión,
    # dependencias y qué archivos XML/CSV hay que cargar (y en qué orden).
    "name": "Biblioteca · Mi primer módulo Odoo 19",
    "summary": "Ejemplo didáctico: modelos, campos, vistas, menús, seguridad y tests",
    "version": "19.0.1.0.0",  # en Odoo 17+ se usa 19.0.<mayor>.<menor>.<patch>
    "category": "Tutoriales/Odoo 19",
    "author": "Tú",
    "website": "https://www.odoo.com/documentation/19.0/developer/",
    "license": "LGPL-3",
    "description": """
    Módulo de aprendizaje para entender las bases del desarrollo en Odoo 19.

    Contiene un modelo (biblioteca.libro), campos simples y relacionales,
    campos calculados, restricciones Python, vistas list/form/search,
    una acción, menús, permisos y datos de ejemplo.
    """,
    # Odoo cargará antes los módulos listados aquí. "base" siempre está instalado,
    # pero hay que declararlo para recibir sus actualizaciones.
    "depends": ["base", "web"],  # web = interfaz de usuario (backend)
    # ORDEN IMPORTANTE: seguridad -> vistas -> datos.
    "data": [
        "security/ir.model.access.csv",
        "views/libro_views.xml",
        "data/libro_data.xml",
    ],
    # Los datos demo sólo se cargan si la BD se crea sin --without-demo=all.
    "demo": [
        "demo/libro_demo.xml",
    ],
    "application": True,   # aparece como app en el panel de Apps
    "installable": True,
}
