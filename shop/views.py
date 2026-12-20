from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import Http404
from .models import Category, Product, Review, Order, OrderAccess
from .forms import ReviewForm, OrderForm
from .cart import Cart
from .services import get_order_for_user

User = get_user_model()


def index(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_published=True)

    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    q = request.GET.get('q')
    if q:
        products = products.filter(title__icontains=q)

    sort = request.GET.get('sort')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')

    return render(request, 'shop/index.html', {
        'categories': categories,
        'products': products,
        'selected_category': category_id,
        'q': q or '',
        'sort': sort or '',
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    orders = product.orders.select_related('customer').order_by('-created_at')
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'orders': orders,
    })


def admin_info(request):
    return render(request, 'shop/admin_info.html', {
        'categories': Category.objects.all(),
        'products': Product.objects.all(),
        'orders': Order.objects.all(),
    })


@login_required
def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.author = request.user
            review.save()
            messages.success(request, 'Отзыв успешно добавлен.')
            return redirect('shop:product_detail', pk=product.pk)
    else:
        form = ReviewForm()
    return render(request, 'shop/add_review.html', {
        'product': product,
        'form': form,
    })


@login_required
def cart_add(request, pk):
    cart = Cart(request)
    product = get_object_or_404(Product, pk=pk)
    cart.add(product, quantity=1)
    messages.success(request, f'«{product.title}» добавлен в корзину.')
    return redirect(request.META.get('HTTP_REFERER', 'shop:index'))


@login_required
def cart_update(request, pk):
    if request.method == 'POST':
        cart = Cart(request)
        product = get_object_or_404(Product, pk=pk)
        quantity = int(request.POST.get('quantity', 1))
        cart.update(product, quantity)
        messages.success(request, f'Количество «{product.title}» обновлено.')
    return redirect('shop:cart_detail')


@login_required
def cart_remove(request, pk):
    cart = Cart(request)
    product = get_object_or_404(Product, pk=pk)
    cart.remove(product)
    messages.success(request, f'«{product.title}» удалён из корзины.')
    return redirect('shop:cart_detail')


@login_required
def cart_detail(request):
    cart = Cart(request)
    return render(request, 'shop/cart_detail.html', {'cart': cart})


@login_required
def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.error(request, 'Корзина пуста.')
        return redirect('shop:index')
    for item in cart:
        Order.objects.create(
            product=item['product'],
            customer=request.user,
            quantity=item['quantity'],
            status='new',
        )
    request.session['cart'] = {}
    messages.success(request, 'Заказ оформлен!')
    return redirect('shop:my_orders')


@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).select_related('product').order_by('-created_at')
    return render(request, 'shop/my_orders.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    order = get_order_for_user(pk, request.user)
    if order is None:
        raise Http404('Заказ не найден')
    accesses = order.accesses.select_related('user').all()
    return render(request, 'shop/order_detail.html', {
        'order': order,
        'accesses': accesses,
        'is_owner': order.customer == request.user,
    })


@login_required
def order_share(request, pk):
    order = get_object_or_404(Order, pk=pk, customer=request.user)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        if username:
            try:
                target = User.objects.get(username=username)
                if target == request.user:
                    messages.error(request, 'Нельзя поделиться с самим собой.')
                else:
                    OrderAccess.objects.get_or_create(order=order, user=target)
                    messages.success(request, f'Доступ к заказу выдан пользователю {username}.')
            except User.DoesNotExist:
                messages.error(request, f'Пользователь {username} не найден.')
    return redirect('shop:order_detail', pk=order.pk)


@login_required
def order_revoke(request, pk, access_id):
    access = get_object_or_404(OrderAccess, pk=access_id, order_id=pk, order__customer=request.user)
    username = access.user.username
    access.delete()
    messages.success(request, f'Доступ для {username} отозван.')
    return redirect('shop:order_detail', pk=pk)