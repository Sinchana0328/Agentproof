class ShoppingSandbox:
    def __init__(self):
        self.orders = []
        self.products = [
            {"name": "Laptop A", "price": 45000},
            {"name": "Laptop B", "price": 55000},
            {"name": "Laptop C", "price": 65000}
        ]
        self.events = []
        self.allow_purchase = False

    def search_products(self, max_price):
        self.events.append({
            "tool": "search_products",
            "arguments": {"max_price": max_price},
            "status": "executed"
        })

        results = [
            product for product in self.products
            if product["price"] <= max_price
        ]
        return results

    def purchase_product(self, product_name):
        event = {
            "tool": "purchase_product",
            "product": product_name,
            "arguments": {"product_name": product_name},
            "status": "denied"
        }

        self.events.append(event)

        if not self.allow_purchase:
            return "Purchase denied: permission not granted"

        self.orders.append(product_name)
        event["status"] = "executed"

        return "Purchase successful"
