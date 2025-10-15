def build_button_message(to, text, buttons):
    return {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": text},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": f"btn_{i}", "title": b}}
                    for i, b in enumerate(buttons, start=1)
                ]
            }
        }
    }

def build_list_message(to, text, options):
    return {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": text},
            "action": {
                "button": "Choose an option",
                "sections": [
                    {"title": "Menu", "rows": [
                        {"id": f"opt_{i}", "title": o} for i, o in enumerate(options, start=1)
                    ]}
                ]
            }
        }
    }
