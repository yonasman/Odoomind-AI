from odoo import models, fields, api
from odoo.http import request
from odoo.exceptions import UserError
import requests
import logging
import json

_logger = logging.getLogger(__name__)

class OdooMindAI(models.Model):
    _name = 'odoomind.ai'
    _description = 'OdooMind AI Service Integration'

    name = fields.Char(string="Prompt", required=True)
    ai_response = fields.Text(string="AI Response")

    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

    def _get_api_key(self):
        return request.env['ir.config_parameter'].sudo().get_param('odoomind.groq_api_key')

    @api.model
    def _call_ai(self, prompt):
        GROQ_API_KEY = self._get_api_key()
        try:
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are OdooMind AI, an ERP assistant. "
                            "When generating a quotation, respond only in valid JSON like this:\n"
                            "{"
                            "\"customer\": \"Customer Name\", "
                            "\"order_lines\": [{\"product\": \"Product Name\", \"qty\": 10, \"unit_price\": 100}], "
                            "\"notes\": \"Optional notes\""
                            "}\n"
                            "Always return the product(if laptops, then Laptop ) and customer(if abebe, then Abebe) name in title case and singular. "
                            "Do not add or change anything."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
            }
            response = requests.post(self.GROQ_API_URL, json=payload, headers=headers, timeout=30)
            if response.status_code == 200:
                result = response.json()
                message = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                return message or "No response text received."
            else:
                _logger.error("AI API Error: %s", response.text)
                return f"Error from AI API: {response.text}"
        except Exception as e:
            _logger.exception("AI call failed")
            return f"AI call failed: {str(e)}"

    @api.model
    def call_ai_and_create_sale(self, prompt):
        _logger.info("Received prompt: %s", prompt)
        ai_reply = self._call_ai(prompt)
        if not ai_reply:
            ai_reply = f"(Simulated AI) Creating order for: {prompt}"

        _logger.info("AI replied: %s", ai_reply)

        # --- Step 1: Parse AI JSON ---
        try:
            data = json.loads(ai_reply)
            print(data)
        except json.JSONDecodeError:
            _logger.warning("Failed to parse AI response as JSON: %s", ai_reply)
            return {"error": "Invalid AI response format", "ai_response": ai_reply}

        customer_name = data.get("customer")
        order_lines_data = data.get("order_lines", [])
        notes = data.get("notes", "")

        # --- Step 2: Find or create partner ---
        partner = None
        if customer_name:
            partner = self.env['res.partner'].search([('name', '=', customer_name)], limit=1)
        print(partner)
        if not partner:
            return {
                "success": False,
                "prompt": prompt,
                "ai_response": ai_reply,
                "customer": partner.name,
            }
            # partner = self.env.ref('base.res_partner_1', raise_if_not_found=False)
            # if not partner:
            #     return {"error": "No partner found"}

        # --- Step 3: Build order lines ---
        order_lines = []
        for line in order_lines_data:
            product_name = line.get("product")
            qty = line.get("qty", 1)
            price_unit = line.get("unit_price", 0)

            product = self.env['product.product'].search([('name', '=', product_name)], limit=1)
            print(product)
            if not product:
                return {
                    "success": False,
                    "prompt": prompt,
                    "ai_response": ai_reply,
                    "customer": partner.name
                }
                # raise UserError("The product not found. Please create it first.")
                # _logger.warning("Product '%s' not found. Using first available product.", product_name)
                # product = self.env['product.product'].search([], limit=1)
                # if not product:
                #     return {"error": f"No product found for line: {product_name}"}

            order_lines.append((0, 0, {
                'product_id': product.id,
                'product_uom_qty': qty,
                'price_unit': price_unit or product.list_price,
            }))

        # --- Step 4: Create Sales Order ---
        order = self.env['sale.order'].create({
            'partner_id': partner.id,
            'order_line': order_lines,
            'note': notes,
        })
        _logger.info("Sales Order created: %s", order.name)

        # --- Step 5: Save AI record ---
        record = self.create({
            'name': prompt,
            'ai_response': ai_reply,
        })

        return {
            "success":True,
            "prompt": prompt,
            "ai_response": ai_reply,
            "customer": partner.name,
            "sale_order": order.name,
            "order_id": order.id,
            "order_lines": [(line[2]['product_id'], line[2]['product_uom_qty']) for line in order_lines]
        }
