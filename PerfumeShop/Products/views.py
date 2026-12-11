from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import ProtectedError
from .models import Product

@login_required
def product_list(request):
    products = Product.objects.all()
    return render(request, 'product_list.html', {
        'products': products
    })

@login_required
def add_product(request):
    # NEW: only superadmin
    if not request.user.is_superuser:
        messages.error(request, 'Only the superadmin can do this.')
        return redirect('product_list')

    if request.method == 'POST':
        Product.objects.create(
            name=request.POST['name'],
            brand=request.POST['brand'],
            price=request.POST['price'],
            quantity=request.POST['quantity'],
            description=request.POST['description'],
            category=request.POST['category'],
            size=request.POST['size'],
        )
        messages.success(request, 'Product added successfully!')
        return redirect('product_list')

    return render(request, 'add_product.html')

@login_required
def edit_product(request, id):
    # NEW: only superadmin
    if not request.user.is_superuser:
        messages.error(request, 'Only the superadmin can do this.')
        return redirect('product_list')

    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        product.name = request.POST['name']
        product.brand = request.POST['brand']
        product.price = request.POST['price']
        product.quantity = request.POST['quantity']
        product.description = request.POST['description']
        product.category = request.POST['category']
        product.size = request.POST['size']
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')

    return render(request, 'edit_product.html', {
        'product': product
    })

@login_required
def delete_product(request, id):
    # NEW: only superadmin
    if not request.user.is_superuser:
        messages.error(request, 'Only the superadmin can do this.')
        return redirect('product_list')

    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        # NEW: no crash if the perfume has orders
        try:
            product.delete()
            messages.success(request, 'Product deleted successfully!')
        except ProtectedError:
            messages.error(request, 'Cannot delete: this perfume has orders.')
        return redirect('product_list')

    return render(request, 'delete_product.html', {
        'product': product
    })