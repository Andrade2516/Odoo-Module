
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SimpleSaleOrder(models.Model):
    _name = 'simple.sale.order'
    _description = 'Simple Sales Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_order desc'

    name = fields.Char(
        string='Order Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New'
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True
    )

    date_order = fields.Datetime(
        string='Order Date',
        default=fields.Datetime.now,
        required=True
    )

    order_line_ids = fields.One2many(
        'simple.sale.order.line',
        'order_id',
        string='Order Lines'
    )

    amount_untaxed = fields.Float(
        string='Untaxed Amount',
        compute='_compute_amount_total',
        store=True
    )

    amount_tax = fields.Float(
        string='Tax',
        compute='_compute_amount_total',
        store=True
    )

    amount_total = fields.Float(
        string='Total',
        compute='_compute_amount_total',
        store=True,
        tracking=True
    )

    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('quotation', 'Quotation'),
            ('confirmed', 'Confirmed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True
    )

    @api.depends(
        'order_line_ids.subtotal',
        'order_line_ids.tax_amount',
        'order_line_ids.amount_total'
    )
    def _compute_amount_total(self):
        for order in self:
            order.amount_untaxed = sum(
                order.order_line_ids.mapped('subtotal')
            )
            order.amount_tax = sum(
                order.order_line_ids.mapped('tax_amount')
            )
            order.amount_total = sum(
                order.order_line_ids.mapped('amount_total')
            )
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'simple.sale.order'
                    ) or 'New'
                )

        return super().create(vals_list)


    def action_send_quotation(self):
        for order in self:
            if not order.order_line_ids:
                raise ValidationError(
                'You cannot send a quotation without products.'
            )

        if order.state == 'draft':
            order.state = 'quotation'

    def action_confirm(self):
        for order in self:
            if order.state == 'quotation':
                order.state = 'confirmed'

    def action_cancel(self):
        for order in self:
            if order.state != 'cancelled':
                order.state = 'cancelled'

    def action_reset_to_draft(self):
        for order in self:
            if order.state == 'cancelled':
                order.state = 'draft'

