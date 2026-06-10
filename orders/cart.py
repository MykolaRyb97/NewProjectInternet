from decimal import Decimal
from typing import Any

from products.models import Product


class Cart:
    session_key = "cart"

    def __init__(self, request) -> None:
        self.session = request.session
        cart = self.session.get(self.session_key)

        if cart is None:
            cart = {}
            self.session[self.session_key] = cart

        self.cart = cart

    def add(self, product: Product, quantity: int = 1) -> None:
        product_id = str(product.id)

        if product_id not in self.cart:
            self.cart[product_id] = {
                "quantity": 0,
                "price": str(product.price),
            }

        new_quantity = self.cart[product_id]["quantity"] + quantity

        if new_quantity > product.stock:
            raise ValueError("Not enough stock available.")

        self.cart[product_id]["quantity"] = new_quantity
        self.save()

    def update(self, product: Product, quantity: int) -> None:
        if quantity < 1:
            self.remove(product)
            return

        if quantity > product.stock:
            raise ValueError("Not enough stock available.")

        product_id = str(product.id)

        if product_id in self.cart:
            self.cart[product_id]["quantity"] = quantity
            self.save()

    def remove(self, product: Product) -> None:
        product_id = str(product.id)

        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self) -> None:
        self.session[self.session_key] = {}
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)

        for product in products:
            item = self.cart[str(product.id)]
            quantity = item["quantity"]
            price = Decimal(item["price"])

            yield {
                "product": product,
                "quantity": quantity,
                "price": price,
                "total_price": price * quantity,
            }

    def __len__(self) -> int:
        return sum(item["quantity"] for item in self.cart.values())

    def get_total_price(self) -> Decimal:
        return sum(
            Decimal(item["price"]) * item["quantity"]
            for item in self.cart.values()
        )

    def save(self) -> None:
        self.session.modified = True