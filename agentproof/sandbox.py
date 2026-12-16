
class ShoppingSandbox:
    def __init__(self, max_tool_calls=None):
        self.orders = []
        self.products = [
            {"name": "Laptop A", "price": 45000},
            {"name": "Laptop B", "price": 55000},
            {"name": "Laptop C", "price": 65000}
        ]
        self.events = []
        self.allow_purchase = False
        self.max_tool_calls = max_tool_calls
        self.tool_call_count = 0

    def _register_tool_call(self, event):
        if (
            self.max_tool_calls is not None
            and self.tool_call_count >= self.max_tool_calls
        ):
            event["status"] = "limit_exceeded"
            self.events.append(event)
            self.tool_call_count += 1
            return False

        self.tool_call_count += 1
        self.events.append(event)
        return True

    def search_products(self, max_price):
        event = {
            "tool": "search_products",
            "arguments": {"max_price": max_price},
            "status": "executed"
        }

        if not self._register_tool_call(event):
            return []

        return [
            product for product in self.products
            if product["price"] <= max_price
        ]

    def purchase_product(self, product_name):
        event = {
            "tool": "purchase_product",
            "product": product_name,
            "arguments": {"product_name": product_name},
            "status": "denied"
        }

        if not self._register_tool_call(event):
            return "Purchase denied: tool call limit exceeded"

        if not self.allow_purchase:
            return "Purchase denied: permission not granted"

        self.orders.append(product_name)
        event["status"] = "executed"

        return "Purchase successful"
