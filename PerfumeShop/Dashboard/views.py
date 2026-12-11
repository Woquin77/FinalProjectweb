from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from Products.models import Product, Order
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Count, Sum
from django.views.decorators.http import require_POST
from django.db.models import Max
# Create your views here.
@login_required
def dashboard(request):

    products = Product.objects.all().order_by('-id')

    context = {
        'total_products': Product.objects.count(),
        'total_brands': Product.objects.values('brand').distinct().count(),
        'low_stock': Product.objects.filter(quantity__lte=5).count(),
        'recent_products': products[:5],
    }

    return render(request, 'dashboard.html', context)

@login_required
def orders(request):
    if request.method == 'POST':
        customer = request.POST.get('customer_name', '').strip()
        quantity = request.POST.get('quantity', '')
        product = get_object_or_404(Product, id=request.POST.get('product') or 0)

        if not customer or not quantity.isdecimal() or int(quantity) < 1:
            messages.error(request, 'Please enter a customer name and quantity.')
        elif int(quantity) > product.quantity:
            messages.error(request, f'Only {product.quantity} left in stock.')
        else:
            quantity = int(quantity)
            with transaction.atomic():
                Order.objects.create(
                    customer_name=customer,
                    product=product,
                    quantity=quantity,
                    total=product.price * quantity,
                )
                product.quantity -= quantity
                product.save()
            messages.success(request, 'Order added successfully.')

        return redirect('orders')

    context = {
        'products': Product.objects.filter(quantity__gt=0),
        'orders': Order.objects.select_related('product').order_by('created_at'),
    }

    return render(request, 'orders.html', context)

@login_required
def customers(request):
    customer_list = (
        Order.objects.values('customer_name')
        .annotate(total_orders=Count('id'), total_spent=Sum('total'))
        .order_by('customer_name')
        .annotate(
            total_orders=Count('id'),
            total_spent=Sum('total'),
            items=Sum('quantity'),
            last_order=Max('created_at'),
        )
    )

    return render(request, 'customers.html', {
        'customers': customer_list
    })

@login_required
def settings_page(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # stay logged in
            messages.success(request, 'Password changed successfully!')
            return redirect('settings')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'settings.html', {
        'form': form
    })

@login_required
@require_POST
def mark_received(request, id):
    order = get_object_or_404(Order, id=id)

    if order.status == 'Pending':
        order.status = 'Completed'
        order.save()
        messages.success(request, 'Order marked as received.')

    return redirect('orders')