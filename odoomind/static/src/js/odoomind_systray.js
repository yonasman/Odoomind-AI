/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

export class OdooMindSystray extends Component {
    setup() {
        this.state = useState({
            visible: false,
            message: "",
            messages: [],
            voiceEnabled: true,  // toggleable later if you wish
        });
        this.csrfToken = window.odoo.csrf_token;
    }

    toggleChat() {
        this.state.visible = !this.state.visible;
    }

    onInputChange(ev) {
        this.state.message = ev.target.value;
    }

    onEnterKey(ev) {
        if (ev.key === "Enter") this.sendMessage();
    }

    async recordVoice() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = "en-US";
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.start();
            recognition.onresult = (event) => {
                const voiceText = event.results[0][0].transcript;
                this.state.message = voiceText; // auto-fill input
            };
            recognition.onerror = (event) => {
                console.error("Voice recognition error:", event.error);
            };
        } catch (err) {
            console.error("Microphone access denied or unsupported:", err);
            alert("🎤 Microphone not available. Please enable permissions.");
        }
    }

    // 🗣️ Voice output function (Text-to-Speech)
    speakText(text) {
        const cleaned = text.replace(/[^a-zA-Z0-9 ]/g, '');

        if (!this.state.voiceEnabled) return;
        if ('speechSynthesis' in window) {
            const utter = new SpeechSynthesisUtterance(cleaned);
            utter.lang = "en-US";
            utter.pitch = 1;
            utter.rate = 1;
            utter.volume = 1;
            window.speechSynthesis.speak(utter);
        } else {
            console.warn("Speech synthesis not supported in this browser.");
        }
    }

    async sendMessage() {
        const msgText = this.state.message.trim();
        if (!msgText) return;

        // Add user message
        this.state.messages.push({ text: msgText, fromUser: true });
        this.state.message = "";

        try {
            const aiResponse = await rpc("/odoomind/ai/saleorder", {
                prompt: msgText,
                csrf_token: this.csrfToken,
            });

            let botMessage = {};
            if (aiResponse.success) {
                botMessage = {
                    text: `🤖 Your Sales Order ${aiResponse.sale_order} Created Successfully.`,
                    fromUser: false,
                };
            } else {
                botMessage = {
                    text: `❌ Customer or product does not exist. Please check!`,
                    fromUser: false,
                };
            }

            this.state.messages.push(botMessage);

            // Speak the response aloud
            this.speakText(botMessage.text);

            // Auto-scroll
            const messagesContainer = document.querySelector(".odoomind-chat-messages");
            if (messagesContainer) {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }
        } catch (err) {
            console.error("RPC Error:", err);
            const errorMsg = "❌ AI service or backend error. Please check logs.";
            this.state.messages.push({ text: errorMsg, fromUser: false });
            this.speakText(errorMsg);
        }
    }
}

OdooMindSystray.template = "odoomind.Systray";
registry.category("systray").add("OdooMindSystray", {
    Component: OdooMindSystray,
    sequence: 100,
});
