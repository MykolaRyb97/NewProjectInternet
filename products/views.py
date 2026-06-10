from django.shortcuts import render

# Create your views here.
from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Q, QuerySet
from django.shortcuts import redirect
from django.views.generic import DetailView, ListView

from .forms import ReviewForm
from .models import Category, Product


class ProductListView(ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"
    paginate_by = 6

    def get_queryset(self) -> QuerySet[Product]:
        queryset = (
            Product.objects.filter(is_active=True)
            .select_related("category")
        )

        query = self.request.GET.get("q")
        category_slug = self.request.GET.get("category")
        min_price = self.request.GET.get("min_price")
        max_price = self.request.GET.get("max_price")
        sort = self.request.GET.get("sort")

        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) | Q(description__icontains=query)
            )

        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if sort == "price_asc":
            queryset = queryset.order_by("price")
        elif sort == "price_desc":
            queryset = queryset.order_by("-price")
        elif sort == "newest":
            queryset = queryset.order_by("-created_at")
        else:
            queryset = queryset.order_by("-created_at")

        return queryset

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["current_query"] = self.request.GET.get("q", "")
        context["current_category"] = self.request.GET.get("category", "")
        context["current_min_price"] = self.request.GET.get("min_price", "")
        context["current_max_price"] = self.request.GET.get("max_price", "")
        context["current_sort"] = self.request.GET.get("sort", "")
        return context

class ProductDetailView(DetailView):
    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"
    slug_url_kwarg = "slug"

    def get_queryset(self) -> QuerySet[Product]:
        return (
            Product.objects.filter(is_active=True)
            .select_related("category")
            .prefetch_related("reviews__user")
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        product = self.object
        context["reviews"] = product.reviews.select_related("user")
        context["average_rating"] = product.reviews.aggregate(
            avg_rating=Avg("rating")
        )["avg_rating"]
        context["review_form"] = ReviewForm()
        return context

    def post(self, request, *args: Any, **kwargs: Any):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to leave a review.")
            return redirect("login")

        self.object = self.get_object()
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.product = self.object
            review.user = request.user
            review.save()
            messages.success(request, "Review added successfully.")
            return redirect("products:product_detail", slug=self.object.slug)

        context = self.get_context_data()
        context["review_form"] = form
        return self.render_to_response(context)