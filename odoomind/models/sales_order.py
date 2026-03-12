from odoo import models, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.model
    def run_ai_flow(self, prompt):
        ai_service = self.env['odoomind.ai'].sudo()
        result = ai_service.call_ai_and_create_sale(prompt)
        return result
