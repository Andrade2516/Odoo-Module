
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SimpleSaleOrderLine(models.Model):
    _name = 'simple.sale.order.line'
    _description = 'Simple Sales Order Line'

    order_id = fields.Many2one(
        'simple.sale.order',
        string='Sales Order',
        required=True,
        ondelete='cascade'
    )

    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )

    quantity = fields.Float(
        string='Quantity',
        default=1.0,
        required=True
    )

    price_unit = fields.Float(
        string='Unit Price',
        required=True
    )

    tax_ids = fields.Many2many(
        comodel_name='account.tax',
        relation='simple_sale_order_line_tax_rel',
        column1='line_id',
        column2='tax_id',
        string='Taxes',
        domain="[('type_tax_use', '=', 'sale')]",
        compute='_compute_tax_ids',
        store=True,
        readonly=False,
        precompute=True
    )

    subtotal = fields.Float(
        string='Subtotal',
        compute='_compute_amounts',
        store=True
    )

    tax_amount = fields.Float(
        string='Tax',
        compute='_compute_amounts',
        store=True
    )

    amount_total = fields.Float(
        string='Total',
        compute='_compute_amounts',
        store=True
    )

    @api.depends('product_id')
    @api.depends_context('company')
    def _compute_tax_ids(self):
        for line in self:
            taxes = line.product_id.taxes_id._filter_taxes_by_company(
                self.env.company
            ) if line.product_id else self.env['account.tax']
            line.tax_ids = taxes

    @api.depends('quantity', 'price_unit', 'tax_ids', 'product_id', 'order_id.partner_id')
    @api.depends_context('company')
    def _compute_amounts(self):
        company = self.env.company
        for line in self:
            result = line.tax_ids.compute_all(
                line.price_unit,
                currency=company.currency_id,
                quantity=line.quantity,
                product=line.product_id,
                partner=line.order_id.partner_id
            )
            line.subtotal = result['total_excluded']
            line.tax_amount = result['total_included'] - result['total_excluded']
            line.amount_total = result['total_included']

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.price_unit = self.product_id.lst_price
            self.tax_ids = self.product_id.taxes_id._filter_taxes_by_company(
                self.env.company
            )
        else:
            self.tax_ids = False

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError(
                    'The product quantity must be greater than zero.'
                )
