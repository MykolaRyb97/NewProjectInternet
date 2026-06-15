from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse

from products.models import Product

from .cart import Cart
from .models import Order, OrderItem
from .forms import CheckoutForm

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

@login_required
def checkout(request):
    cart = Cart(request)

    if len(cart) == 0:
        messages.error(request, "Your cart is empty.")
        return redirect("orders:cart_detail")

    if request.method == "POST":
        form = CheckoutForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        user=request.user,
                        total_price=cart.get_total_price(),
                        shipping_address=form.cleaned_data["shipping_address"],
                    )

                    for item in cart:
                        product = item["product"]
                        quantity = item["quantity"]

                        product = Product.objects.select_for_update().get(id=product.id)

                        if quantity > product.stock:
                            raise ValueError(
                                f"Not enough stock for {product.name}."
                            )

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=quantity,
                            price=item["price"],
                        )

                        product.stock -= quantity
                        product.save(update_fields=["stock"])

                    send_mail(
                        subject=f"Order #{order.id} created",
                        message=(
                            f"Your order #{order.id} was created successfully.\n"
                            f"Total: {order.total_price}\n"
                            f"Payment method: {form.cleaned_data['payment_method']}"
                        ),
                        from_email=None,
                        recipient_list=[form.cleaned_data["email"]],
                        fail_silently=True,
                    )

                    send_mail(
                        subject=f"New order #{order.id}",
                        message=(
                            f"New order from {form.cleaned_data['full_name']}.\n"
                            f"Total: {order.total_price}"
                        ),
                        from_email=None,
                        recipient_list=["admin@example.com"],
                        fail_silently=True,
                    )

                    cart.clear()
                    messages.success(request, "Order created successfully.")
                    return redirect("orders:checkout_success", order_id=order.id)

            except ValueError as error:
                messages.error(request, str(error))
    else:
        form = CheckoutForm(
            initial={
                "full_name": request.user.get_full_name(),
                "email": request.user.email,
            }
        )

    return render(
        request,
        "orders/checkout.html",
        {
            "cart": cart,
            "form": form,
        },
    )


@login_required
def checkout_success(request, order_id: int):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(
        request,
        "orders/checkout_success.html",
        {"order": order},
    )