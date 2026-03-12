from odoo import http
from odoo.http import request

class OdooMindController(http.Controller):

    @http.route('/odoomind/ai/saleorder', type='json', auth='user', csrf=True)
    def ai_sale_order(self, prompt):
        sale_order = request.env['sale.order'].sudo()
        result = sale_order.run_ai_flow(prompt)
        return result
