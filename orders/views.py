from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product

from .cart import Cart


def cart_detail(request):
    cart = Cart(request)
    return render(
        request,
        "orders/cart_detail.html",
        {"cart": cart},
    )


@require_POST
def cart_add(request, product_id: int):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get("quantity", 1))

    try:
        cart.add(product=product, quantity=quantity)
        messages.success(request, "Product added to cart.")
    except ValueError as error:
        messages.error(request, str(error))

    return redirect("orders:cart_detail")


@require_POST
def cart_update(request, product_id: int):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get("quantity", 1))

    try:
        cart.update(product=product, quantity=quantity)
        messages.success(request, "Cart updated.")
    except ValueError as error:
        messages.error(request, str(error))

    return redirect("orders:cart_detail")


@require_POST
def cart_remove(request, product_id: int):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    cart.remove(product)
    messages.success(request, "Product removed from cart.")

    return redirect("orders:cart_detail")