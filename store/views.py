
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
def home(request):
    products = Product.objects.all()
    return render(request, 'store/home.html', {'products': products})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})
    product_id = str(product_id)

    cart[product_id] = cart.get(product_id, 0) + 1

    request.session['cart'] = cart
    return redirect('cart')

def cart(request):
    cart_data = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

def update_cart(request, product_id):
    cart_data = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart_data:
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            del cart_data[product_id]
        else:
            cart_data[product_id] = quantity

    request.session['cart'] = cart_data
    return redirect('cart')


def remove_from_cart(request, product_id):
    cart_data = request.session.get('cart', {})
    product_id = str(product_id)

    cart_data.pop(product_id, None)
    request.session['cart'] = cart_data

    return redirect('cart')

def checkout(request):
    cart_data = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        if not cart_items:
            return redirect('home')

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            total_amount=total,
            address=f"Name: {name}\nPhone: {phone}\nAddress: {address}"
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price
            )

        request.session['cart'] = {}

        return render(request, 'store/order_success.html', {
            'order': order
        })

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'store/login.html', {'form': form})


def user_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')
