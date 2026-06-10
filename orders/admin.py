from django.contrib import admin
from django.db.models import Sum

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "status",
        "total_price",
        "items_count",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "user__email", "shipping_address")
    readonly_fields = ("created_at", "updated_at")
    inlines = (OrderItemInline,)
    actions = ("mark_as_paid", "mark_as_shipped", "mark_as_cancelled")

    def items_count(self, obj: Order) -> int:
        result = obj.items.aggregate(total=Sum("quantity"))
        return result["total"] or 0

    items_count.short_description = "Items"

    @admin.action(description="Mark selected orders as paid")
    def mark_as_paid(self, request, queryset) -> None:
        queryset.update(status=Order.Status.PAID)

    @admin.action(description="Mark selected orders as shipped")
    def mark_as_shipped(self, request, queryset) -> None:
        queryset.update(status=Order.Status.SHIPPED)

    @admin.action(description="Mark selected orders as cancelled")
    def mark_as_cancelled(self, request, queryset) -> None:
        queryset.update(status=Order.Status.CANCELLED)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "price")
    list_filter = ("product",)
    search_fields = ("order__id", "product__name")