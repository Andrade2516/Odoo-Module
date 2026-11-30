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

    # Descuento porcentual exclusivo de esta línea: 0 = precio completo,
    # 100 = línea totalmente bonificada. Se aplica a precio * cantidad antes
    # de que el motor fiscal calcule la base imponible y los impuestos.
    discount = fields.Float(
        string='Discount (%)',
        default=0.0,
        digits=(16, 2),
        help='Porcentaje de descuento de la línea, aplicado antes de calcular los impuestos.'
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

    @api.depends(
        'quantity', 'price_unit', 'discount', 'tax_ids',
        'product_id', 'order_id.partner_id'
    )
    @api.depends_context('company')
    def _compute_amounts(self):
        """Recalcula la base, el impuesto y el total de cada línea.

        En Odoo 19 el descuento forma parte de la 'base line' fiscal y no es
        un argumento de compute_all(). Al construir esa base line con el
        descuento de la línea, el motor estándar de impuestos obtiene la base
        ya descontada y respeta impuestos incluidos/excluidos, múltiples
        impuestos, grupos de impuestos y el redondeo de la compañía.
        """
        AccountTax = self.env['account.tax']
        for line in self:
            company = self.env.company
            base_line = AccountTax._prepare_base_line_for_taxes_computation(
                line,
                tax_ids=line.tax_ids,
                quantity=line.quantity,
                partner_id=line.order_id.partner_id,
                currency_id=company.currency_id,
                price_unit=line.price_unit,
                discount=line.discount,
                product_id=line.product_id,
            )
            AccountTax._add_tax_details_in_base_line(base_line, company)
            AccountTax._round_base_lines_tax_details([base_line], company)

            # total_excluded_currency es la base imponible tras el descuento;
            # la diferencia con total_included_currency es el impuesto.
            line.subtotal = base_line['tax_details']['total_excluded_currency']
            line.amount_total = base_line['tax_details']['total_included_currency']
            line.tax_amount = line.amount_total - line.subtotal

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

    @api.constrains('discount')
    def _check_discount(self):
        """Rechaza porcentajes fuera del rango permitido (0 % - 100 %)."""
        for line in self:
            if line.discount < 0.0 or line.discount > 100.0:
                raise ValidationError(
                    'El descuento debe estar entre 0 % y 100 %.'
                )
