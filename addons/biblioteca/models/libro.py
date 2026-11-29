# =============================================================================
# MODELOS (ORM de Odoo)
# Un modelo es una tabla de PostgreSQL + una clase Python. Odoo crea la tabla
# automáticamente a partir de los campos que declares aquí.
# =============================================================================
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class BibliotecaLibro(models.Model):
    # _name es el identificador técnico: se usa en vistas, acciones, domains...
    _name = "biblioteca.libro"
    _description = "Libro de la biblioteca"
    _order = "titulo asc"  # orden por defecto en las vistas tipo lista

    # -------------------------------------------------------------------------
    # CAMPOS BÁSICOS
    # -------------------------------------------------------------------------
    titulo = fields.Char(
        string="Título",
        required=True,      # restricción a nivel de formulario y de ORM
        index=True,         # crea un índice en la BD (búsquedas más rápidas)
        help="Título del libro. Campo Char = una sola línea de texto.",
    )
    isbn = fields.Char(string="ISBN", size=13, copy=False, help="10 o 13 dígitos")
    autor = fields.Char(string="Autor")
    editorial_id = fields.Many2one(
        "res.partner",                            # modelo destino (modelo nativo de Odoo)
        string="Editorial",
        domain="[('is_company', '=', True)]",     # filtro en la UI
        ondelete="set null",                      # qué hacer al borrar la editorial
    )
    fecha_publicacion = fields.Date(string="Fecha de publicación")
    num_paginas = fields.Integer(string="Nº de páginas", default=1)
    precio = fields.Float(string="Precio", digits=(6, 2))
    disponible = fields.Boolean(string="Disponible", default=True)
    estado = fields.Selection(
        selection=[
            ("borrador", "Borrador"),
            ("disponible", "Disponible"),
            ("prestado", "Prestado"),
        ],
        string="Estado",
        default="borrador",
        required=True,
    )
    descripcion = fields.Text(string="Sinopsis", help="Campo Text = varias líneas.")

    # -------------------------------------------------------------------------
    # CAMPO CALCULADO
    # store=True lo guarda en la BD; @api.depends indica de qué campos depende
    # para recalcularlo. Si te falta un depends, el campo no se actualizará.
    # -------------------------------------------------------------------------
    etiqueta = fields.Char(
        string="Etiqueta",
        compute="_compute_etiqueta",
        store=True,
    )

    @api.depends("titulo", "autor")
    def _compute_etiqueta(self):
        # Los métodos de Odoo reciben un "recordset": 0, 1 o muchos registros.
        # Por eso siempre se itera, aunque normalmente sea uno solo.
        for libro in self:
            libro.etiqueta = "%s — %s" % (
                libro.titulo or "Sin título",
                libro.autor or "Autor desconocido",
            )

    # -------------------------------------------------------------------------
    # RESTRICCIONES PYTHON
    # Se ejecutan al crear (create) y al modificar (write). Si lanzas
    # ValidationError, Odoo aborta la operación y muestra el mensaje.
    # -------------------------------------------------------------------------
    @api.constrains("num_paginas")
    def _check_num_paginas(self):
        for libro in self:
            if libro.num_paginas < 1:
                raise ValidationError("El número de páginas debe ser al menos 1.")

    @api.constrains("isbn")
    def _check_isbn(self):
        for libro in self:
            isbn = libro.isbn
            if isbn and (not isbn.isdigit() or len(isbn) not in (10, 13)):
                raise ValidationError("El ISBN debe tener 10 o 13 dígitos.")

    # -------------------------------------------------------------------------
    # MÉTODOS DE NEGOCIO
    # Un <button type="object"> de una vista llama a un método como este.
    # -------------------------------------------------------------------------
    def action_marcar_disponible(self):
        self.write({"estado": "disponible", "disponible": True})
        return True

    # Odoo ya tiene un "Duplicar" genérico. Lo adaptamos para cambiar el título.
    def copy(self, default=None):
        default = dict(default or {})
        default.setdefault("titulo", "Copia de %s" % self.titulo)
        return super().copy(default)
