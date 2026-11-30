from odoo import Command
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestSimpleSalesDiscounts(TransactionCase):
    """Pruebas de los descuentos por línea y su integración con los impuestos."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.tax_15 = cls.env['account.tax'].create({
            'name': 'Test Discount Sale Tax 15%',
            'amount': 15.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'price_include_override': 'tax_excluded',
        })
        cls.tax_10 = cls.env['account.tax'].create({
            'name': 'Test Discount Sale Tax 10%',
            'amount': 10.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'price_include_override': 'tax_excluded',
        })
        cls.tax_included = cls.env['account.tax'].create({
            'name': 'Test Discount Included Tax 15%',
            'amount': 15.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'price_include_override': 'tax_included',
        })

        cls.product_a = cls.env['product.product'].create({
            'name': 'Test Discount Product A',
            'list_price': 100.0,
            'taxes_id': [Command.set(cls.tax_15.ids)],
        })
        cls.product_b = cls.env['product.product'].create({
            'name': 'Test Discount Product B',
            'list_price': 50.0,
            'taxes_id': [Command.set(cls.tax_10.ids)],
        })
        cls.product_multi_tax = cls.env['product.product'].create({
            'name': 'Test Discount Product Multi Tax',
            'list_price': 100.0,
            'taxes_id': [Command.set((cls.tax_15 + cls.tax_10).ids)],
        })
        cls.product_tax_included = cls.env['product.product'].create({
            'name': 'Test Discount Product Tax Included',
            'list_price': 115.0,
            'taxes_id': [Command.set(cls.tax_included.ids)],
        })

        cls.partner = cls.env['res.partner'].create({
            'name': 'Test Discount Customer',
        })
        cls.order = cls.env['simple.sale.order'].create({
            'partner_id': cls.partner.id,
        })

    def _create_line(self, product, quantity=1.0, price_unit=None, discount=0.0):
        return self.env['simple.sale.order.line'].create({
            'order_id': self.order.id,
            'product_id': product.id,
            'quantity': quantity,
            'price_unit': product.lst_price if price_unit is None else price_unit,
            'discount': discount,
        })

    def test_no_discount_keeps_original_amounts(self):
        line = self._create_line(self.product_a, quantity=2.0, price_unit=100.0)

        self.assertAlmostEqual(line.subtotal, 200.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 30.0, places=2)
        self.assertAlmostEqual(line.amount_total, 230.0, places=2)

    def test_ten_percent_discount_before_excluded_tax(self):
        line = self._create_line(
            self.product_a, quantity=2.0, price_unit=100.0, discount=10.0
        )

        self.assertAlmostEqual(line.subtotal, 180.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 27.0, places=2)
        self.assertAlmostEqual(line.amount_total, 207.0, places=2)
        self.assertAlmostEqual(self.order.amount_untaxed, 180.0, places=2)
        self.assertAlmostEqual(self.order.amount_tax, 27.0, places=2)
        self.assertAlmostEqual(self.order.amount_total, 207.0, places=2)

    def test_different_discounts_on_several_lines(self):
        self._create_line(self.product_a, 2.0, 100.0, 10.0)
        self._create_line(self.product_b, 1.0, 50.0, 20.0)

        self.assertAlmostEqual(self.order.amount_untaxed, 220.0, places=2)
        self.assertAlmostEqual(self.order.amount_tax, 31.0, places=2)
        self.assertAlmostEqual(self.order.amount_total, 251.0, places=2)

    def test_full_discount(self):
        line = self._create_line(
            self.product_a, quantity=2.0, price_unit=100.0, discount=100.0
        )

        self.assertAlmostEqual(line.subtotal, 0.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 0.0, places=2)
        self.assertAlmostEqual(line.amount_total, 0.0, places=2)

    def test_negative_discount_is_rejected(self):
        with self.assertRaisesRegex(ValidationError, 'El descuento debe estar entre 0'):
            self._create_line(self.product_a, 1.0, 100.0, -1.0)

    def test_discount_above_100_is_rejected(self):
        with self.assertRaisesRegex(ValidationError, 'El descuento debe estar entre 0'):
            self._create_line(self.product_a, 1.0, 100.0, 100.01)

    def test_tax_included_in_price_with_discount(self):
        line = self._create_line(
            self.product_tax_included, quantity=1.0, price_unit=115.0, discount=10.0
        )

        self.assertAlmostEqual(line.amount_total, 103.5, places=2)
        self.assertAlmostEqual(line.subtotal, 90.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 13.5, places=2)

    def test_multiple_taxes_with_discount(self):
        line = self._create_line(
            self.product_multi_tax, quantity=1.0, price_unit=100.0, discount=10.0
        )

        self.assertAlmostEqual(line.subtotal, 90.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 22.5, places=2)
        self.assertAlmostEqual(line.amount_total, 112.5, places=2)

    def test_amounts_update_when_discount_changes(self):
        line = self._create_line(self.product_a, 2.0, 100.0, 0.0)
        self.assertAlmostEqual(line.amount_total, 230.0, places=2)

        line.discount = 20.0
        self.assertAlmostEqual(line.subtotal, 160.0, places=2)
        self.assertAlmostEqual(line.tax_amount, 24.0, places=2)
        self.assertAlmostEqual(line.amount_total, 184.0, places=2)
        self.assertAlmostEqual(self.order.amount_total, 184.0, places=2)

    def test_lines_remain_readonly_outside_draft(self):
        view = self.env.ref('simple_sales.view_simple_sale_order_form')
        self.assertIn('readonly="state != \'draft\'"', view.arch_db)

    def test_order_states_and_reference_preserved(self):
        self.assertTrue(self.order.name.startswith('SO'))
        self.assertEqual(self.order.state, 'draft')
        self._create_line(self.product_a, 1.0, 100.0, 10.0)

        self.order.action_send_quotation()
        self.assertEqual(self.order.state, 'quotation')
        self.order.action_confirm()
        self.assertEqual(self.order.state, 'confirmed')
        self.order.action_cancel()
        self.assertEqual(self.order.state, 'cancelled')
        self.order.action_reset_to_draft()
        self.assertEqual(self.order.state, 'draft')
