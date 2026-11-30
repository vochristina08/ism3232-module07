# keyword_model.py
# Author: Christina Vo


class KeywordModel:
    """A stand-in model that uses keyword rules."""

    def decide(self, instructions, history, tools):
        """Return a reply or tool request."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "address" in text and "change" in text:
            import re

            match = re.search(
                r"\b(C\d+)\b.*?\bto\s+(.+)",
                last["content"],
                re.IGNORECASE,
            )
            if match:
                return {
                    "tool": "request_address_change",
                    "arguments": {
                        "order_id": match.group(1).upper(),
                        "new_address": match.group(2).strip(),
                    },
                }
            return {"text": "Please provide your order ID and new address."}
        if "order" in text:
            return {
                "tool": "look_up_order",
                "arguments": {"order_id": last["content"]},
            }
        if "stock" in text or "price" in text or "available" in text:
            return {
                "tool": "check_stock",
                "arguments": {"item": last["content"]},
            }
        if "hello" in text:
            return {"text": "Hello! Welcome to Christina's Closet!"}
        return {"text": "I can help you check an order or product availability."}
