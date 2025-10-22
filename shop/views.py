from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product, Order, OrderItem
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.db import transaction

def _get_cart(session):
    return session.setdefault('cart', {})

def shop_home(request):
    return render(request, 'shop/home.html')

def category_products(request, category):
    products = Product.objects.filter(category=category)
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)
    return render(request, 'shop/category.html', {'products': products, 'category': category})

@require_POST
def add_to_cart(request):
    slug = request.POST.get('slug')
    qty = int(request.POST.get('qty', 1))
    product = get_object_or_404(Product, slug=slug)
    cart = _get_cart(request.session)
    if slug in cart:
        cart[slug]['qty'] += qty
    else:
        cart[slug] = {'name': product.name, 'price': float(product.price), 'qty': qty, 'image': product.image.url if product.image else ''}
    request.session.modified = True
    return JsonResponse({'success': True})

def cart_view(request):
    cart = _get_cart(request.session)
    total = sum(v['price'] * v['qty'] for v in cart.values())
    return render(request, 'shop/cart.html', {'cart': cart, 'total': total})

@require_POST
def update_cart(request):
    slug = request.POST.get('slug')
    qty = int(request.POST.get('qty', 0))
    cart = _get_cart(request.session)
    if slug in cart:
        if qty <= 0:
            del cart[slug]
        else:
            cart[slug]['qty'] = qty
    request.session.modified = True
    return JsonResponse({'success': True})

@transaction.atomic
def checkout(request):
    cart = _get_cart(request.session)
    if not cart:
        return redirect('shop:shop_home')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        total = sum(v['price'] * v['qty'] for v in cart.values())
        order = Order.objects.create(full_name=full_name, email=email, phone=phone, address=address, total_amount=total, paid=True)
        for slug, item in cart.items():
            product = Product.objects.get(slug=slug)
            OrderItem.objects.create(order=order, product=product, quantity=item['qty'], price=item['price'])
        request.session['cart'] = {}
        request.session.modified = True
        return redirect(reverse('shop:success', args=[order.id]))

    total = sum(v['price'] * v['qty'] for v in cart.values())
    return render(request, 'shop/checkout.html', {'cart': cart, 'total': total})

def success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/success.html', {'order': order})

from django.shortcuts import render

def purchase(request):
    return render(request, 'shop/purchase.html')

def payment(request):
    return render(request, 'shop/payment.html')

from django.shortcuts import render




def category_products(request, category):
    all_products = []

    if category == 'fertilizers':
        all_products = [
            {"id": 1, "name": "NPK Fertilizer", "price": 300, "image": "images/shop/fertilizers/npk.jpeg"},
            {"id": 2, "name": "Natural Start", "price": 250, "image": "images/shop/fertilizers/naturalstart.jpeg"},
            {"id": 3, "name": "Solihumic", "price": 200, "image": "images/shop/fertilizers/solihumic.jpeg"},
            {"id": 4, "name": "UgartI", "price": 180, "image": "images/shop/fertilizers/ugarti.jpeg"},
            {"id": 5, "name": "Khumic", "price": 180, "image": "images/shop/fertilizers/khumic.jpeg"},
        ]
    elif category == 'seeds':
        all_products = [
            {"id": 6, "name": "Cotton Seeds", "price": 500, "image": "images/shop/seeds/cottonseeds.jpeg"},
            {"id": 7, "name": "Spinach Seeds", "price": 150, "image": "images/shop/seeds/spinachseeds.jpeg"},
            {"id": 8, "name": "Black Gram Seeds", "price": 300, "image": "images/shop/seeds/blackgramseeds.jpeg"},
            {"id": 9, "name": "Pride Agro", "price": 180, "image": "images/shop/seeds/prideagro.jpeg"},
        ]
    elif category == 'pesticides':
        all_products = [
            {"id": 10, "name": "Miticide", "price": 450, "image": "images/shop/pesticides/miticide.jpeg"},
            {"id": 11, "name": "Humic Acid", "price": 300, "image": "images/shop/pesticides/humicacid.jpeg"},
            {"id": 12, "name": "Feed and Weed", "price": 280, "image": "images/shop/pesticides/feedandweed.jpeg"},
            {"id": 13, "name": "Srit Brised", "price": 280, "image": "images/shop/pesticides/sritbrised.jpeg"},
            {"id": 14, "name": "Urate", "price": 280, "image": "images/shop/pesticides/urate.jpeg"},
            {"id": 15, "name": "Diatomaceous", "price": 280, "image": "images/shop/pesticides/diatomaceous.jpeg"},
        ]

    # 🔍 Handle search filter
    query = request.GET.get('q', '').lower()
    if query:
        products = [p for p in all_products if query in p['name'].lower()]
    else:
        products = all_products

    return render(request, "shop/category.html", {"category": category, "products": products})

def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        total = product.price

        # create a new order for this single product
        order = Order.objects.create(
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            total_amount=total,
            paid=True
        )
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            price=product.price
        )

        return redirect('shop:success', order_id=order.id)

    return render(request, 'shop/payment.html', {'product': product})

