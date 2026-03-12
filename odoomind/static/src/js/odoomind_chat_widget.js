/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";

export class OdooMindSystray extends Component {
    setup() {}
    openChat() {
        alert("🤖 OdooMind AI Assistant is here!");
    }
}
OdooMindSystray.template = "odoomind.Systray";

registry.category("systray").add("OdooMindSystray", { Component: OdooMindSystray });
