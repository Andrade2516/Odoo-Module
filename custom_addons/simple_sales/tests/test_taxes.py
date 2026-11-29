
from odoo import Command
from odoo.tests.common import TransactionCase


class TestSimpleSalesTaxes(TransactionCase):
    """Tests for the automatic product taxes on simple sale order lines."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.tax_15 = cls.env['account.tax'].create({
            'name': 'Test Sale Tax 15%',
            'amount': 15.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'price_include_override': 'tax_excluded',
        })
        cls.tax_10 = cls.env['account.tax'].create({
            'name': 'Test Sale Tax 10%',
            'amount': 10.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'price_include_override': 'tax_excluded',
        })

        cls.taxed_product = cls.env['product.product'].create({
            'name': 'Test Taxed Product',
            'list_price': 1.0,
            'taxes_id': [Command.set(cls.tax_15.ids)],
        })
        cls.other_taxed_product = cls.env['product.product'].create({
            'name': 'Test Other Taxed Product',
            'list_price': 10.0,
            'taxes_id': [Command.set(cls.tax_10.ids)],
        })
        cls.untaxed_product = cls.env['product.product'].create({
            'name': 'Test Untaxed Product',
            'list_price': 5.0,
            'taxes_id': [Command.set([])],
        })

        cls.partner = cls.env['res.partner'].create({
            'name': 'Test Tax Customer',
        })
        cls.order = cls.env['simple.sale.order'].create({
            'partner_id': cls.partner.id,
        })

    def _create_line(self, product, quantity, price_unit):
        return self.env['simple.sale.order.line'].create({
            'order_id': self.order.id,
            'product_id': product.id,
            'quantity': quantity,
            'price_unit': price_unit,
        })

    def test_tax_from_product_is_applied(self):
        line = self._create_line(self.taxed_product, 65.0, 1.0)

        self.assertEqual(line.tax_ids, self.tax_15)
        self.assertAlmostEqual(line.subtotal, 65.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 9.75, places=2)
        self.assertAlmostEqual(line.amount_total, 74.75, places=2)

    def test_order_totals_include_tax(self):
        self._create_line(self.taxed_product, 65.0, 1.0)

        self.assertAlmostEqual(self.order.amount_untaxed, 65.0, places=2)
        self.assertAlmostEqual(self.order.amount_tax, 9.75, places=2)
        self.assertAlmostEqual(self.order.amount_total, 74.75, places=2)

    def test_product_without_taxes(self):
        line = self._create_line(self.untaxed_product, 4.0, 5.0)

        self.assertFalse(line.tax_ids)
        self.assertAlmostEqual(line.subtotal, 20.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 0.0, places=2)
        self.assertAlmostEqual(line.amount_total, 20.0, places=2)

    def test_different_taxes_on_same_order(self):
        self._create_line(self.taxed_product, 65.0, 1.0)
        other_line = self._create_line(self.other_taxed_product, 10.0, 10.0)

        self.assertEqual(other_line.tax_ids, self.tax_10)
        self.assertAlmostEqual(other_line.tax_amount, 10.0, places=2)
        self.assertAlmostEqual(other_line.amount_total, 110.0, places=2)
        self.assertAlmostEqual(self.order.amount_untaxed, 165.0, places=2)
        self.assertAlmostEqual(self.order.amount_tax, 19.75, places=2)
        self.assertAlmostEqual(self.order.amount_total, 184.75, places=2)

    def test_amounts_update_on_quantity_price_and_product_change(self):
        line = self._create_line(self.taxed_product, 65.0, 1.0)

        line.quantity = 10.0
        line.price_unit = 2.0
        self.assertAlmostEqual(line.subtotal, 20.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 3.0, places=2)
        self.assertAlmostEqual(line.amount_total, 23.0, places=2)

        line.product_id = self.other_taxed_product
        self.assertEqual(line.tax_ids, self.tax_10)
        self.assertAlmostEqual(line.tax_amount, 2.0, places=2)
        self.assertAlmostEqual(line.amount_total, 22.0, places=2)

        line.product_id = self.untaxed_product
        self.assertFalse(line.tax_ids)
        self.assertAlmostEqual(line.tax_amount, 0.0, places=2)
        self.assertAlmostEqual(line.amount_total, 20.0, places=2)
