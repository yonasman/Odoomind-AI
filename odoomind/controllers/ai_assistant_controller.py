# controllers/ai_assistant_controller.py
from odoo import http
from odoo.http import request
import json
import requests

class OdooMindController(http.Controller):

    @http.route('/ai/assistant', type='json', auth='user',csrf=False)
    def ai_command(self, command):
        """
        Receives a natural language command from the frontend,
        sends it to Grok (xAI) for interpretation,
        executes the mapped Odoo ORM action,
        and returns a structured response.
        """
        try:
            # Interpret the command using AI
            interpretation = self._interpret_command(command)

            # Execute the interpreted action
            result = self._execute_action(interpretation)

            # Return result to frontend
            return result

        except Exception as e:
            return {'error': str(e)}


    def _interpret_command(self, text):
        """Send user text to Grok AI for structured interpretation."""

        GROK_API_KEY = request.env['ir.config_parameter'].sudo().get_param('odoomind.grok_api_key')

        if not GROK_API_KEY:
            raise ValueError("AI API key not configured in System Parameters.")

        prompt = f"""
        You are OdooMind, an AI assistant that translates natural language commands into structured Odoo actions.
        Example output:
        {{
            "model": "sale.order",
            "action": "create",
            "data": {{
                "partner_name": "Abebe",
                "product": "Laptop",
                "quantity": 10,
                "unit_price": 20000
            }}
        }}
        Command: {text}
        """

        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "grok-2-latest",
            "messages": [{"role": "user", "content": prompt}]
        }

        response = requests.post(
            "https://api.x.ai/v1/chat/completions",
            headers=headers,
            data=json.dumps(payload)
        )

        if response.status_code != 200:
            raise ValueError(f"Grok API error: {response.text}")

        data = response.json()
        content = data["choices"][0]["message"]["content"]

        return json.loads(content)


    def _execute_action(self, interpretation):
        """Map interpreted action to Odoo ORM."""
        model = interpretation.get('model')
        action = interpretation.get('action')
        data = interpretation.get('data', {})

        if model == 'sale.order' and action == 'create':
            partner = request.env['res.partner'].search([('name', '=', data['partner_name'])], limit=1)
            product = request.env['product.product'].search([('name', '=', data['product'])], limit=1)

            if not partner or not product:
                return {'error': 'Partner or product not found.'}

            order = request.env['sale.order'].create({
                'partner_id': partner.id,
                'order_line': [(0, 0, {
                    'product_id': product.id,
                    'product_uom_qty': data['quantity'],
                    'price_unit': data['unit_price'],
                })]
            })

            return {'message': f'Quotation {order.name} created for {data["partner_name"]}.'}

        return {'error': f'Unsupported model/action: {model}/{action}'}
    print("AI called")