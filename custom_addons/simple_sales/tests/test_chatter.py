from odoo import Command
from odoo.tests.common import TransactionCase


class TestSimpleSalesChatter(TransactionCase):
    """Pruebas del chatter y del historial de cambios del pedido."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.partner = cls.env['res.partner'].create({
            'name': 'Test Chatter Customer',
        })
        cls.product = cls.env['product.product'].create({
            'name': 'Test Chatter Product',
            'list_price': 100.0,
            'taxes_id': [Command.clear()],
        })
        cls.order = cls.env['simple.sale.order'].create({
            'partner_id': cls.partner.id,
        })
        # Descarta el seguimiento pendiente de la creación para que los cambios
        # posteriores se registren como mensajes nuevos.
        cls.env.flush_all()
        cls.cr.flush()

    def _flush_tracking(self):
        # En Odoo 19 los mensajes de seguimiento se crean en los precommit hooks.
        self.env.flush_all()
        self.cr.flush()

    def _tracked_field_names(self, order):
        return order.message_ids.sudo().mapped('tracking_value_ids.field_id.name')

    def test_mail_mixins_and_form_chatter(self):
        order_model = self.env['simple.sale.order']

        self.assertIn('mail.thread', order_model._inherit)
        self.assertIn('mail.activity.mixin', order_model._inherit)
        self.assertIn('activity_ids', order_model._fields)

        expected = {'state', 'partner_id', 'amount_total'}
        self.assertTrue(expected.issubset(order_model._track_get_fields()))

        view = self.env.ref('simple_sales.view_simple_sale_order_form')
        self.assertIn('<chatter/>', view.arch_db)

    def test_state_changes_are_tracked(self):
        self.env['simple.sale.order.line'].create({
            'order_id': self.order.id,
            'product_id': self.product.id,
            'quantity': 1.0,
            'price_unit': 100.0,
        })
        self.order.action_send_quotation()
        self._flush_tracking()

        self.assertIn('state', self._tracked_field_names(self.order))

    def test_customer_and_total_changes_are_tracked(self):
        other_partner = self.env['res.partner'].create({
            'name': 'Other Chatter Customer',
        })
        order = self.order.with_context(mail_notrack=False)
        order.partner_id = other_partner
        self.env['simple.sale.order.line'].create({
            'order_id': order.id,
            'product_id': self.product.id,
            'quantity': 2.0,
            'price_unit': 100.0,
        })
        self._flush_tracking()

        tracked_fields = self._tracked_field_names(order)
        self.assertIn('partner_id', tracked_fields)
        self.assertIn('amount_total', tracked_fields)
