from django.shortcuts import render
from .models import Product, Service

# Create your views here.
def marketplace(request):
    featured_products = Product.objects.filter(is_available=True, is_featured=True)[:4]
    featured_services = Service.objects.filter(is_active=True)[:4]
    collection_product = Product.objects.filter(is_available=True).first()
    collection_service = Service.objects.filter(is_active=True).first()
    return render(request, "marketplace/index.html", {
        'featured_products': featured_products,
        'product_categories': Product.Category.choices,
        'featured_services': featured_services,
        'collection_product': collection_product,
        'collection_service': collection_service,
    })

def products(request):
    products_list = Product.objects.filter(is_available=True)
    category = request.GET.get('category', '').strip()
    valid_categories = {choice for choice, _label in Product.Category.choices}
    if category in valid_categories:
        products_list = products_list.filter(category=category)
    else:
        category = ''
    return render(request, "marketplace/products.html", {
        'products': products_list,
        'product_categories': Product.Category.choices,
        'selected_category': category,
    })

def services(request):
    services_list = Service.objects.filter(is_active=True)
    return render(request, "marketplace/services.html", {
        'services': services_list,
    })
