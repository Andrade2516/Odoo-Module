# Los tests viven en la carpeta tests/ y usan TransactionCase:
# cada test corre dentro de una transacción que se deshace al terminar.
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestBibliotecaLibro(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Libro = cls.env["biblioteca.libro"]

    def test_etiqueta_calculada(self):
        libro = self.Libro.create({
            "titulo": "Test",
            "autor": "Autor",
        })
        self.assertEqual(libro.etiqueta, "Test — Autor")

    def test_num_paginas_invalido(self):
        with self.assertRaises(ValidationError):
            self.Libro.create({"titulo": "Mal", "num_paginas": 0})

    def test_marcar_disponible(self):
        libro = self.Libro.create({"titulo": "Préstamo"})
        libro.action_marcar_disponible()
        self.assertEqual(libro.estado, "disponible")
        self.assertTrue(libro.disponible)
