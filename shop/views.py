from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, Order, OrderItem

def shop_view(request):
    products = Product.objects.all()
    for product in products:
        product.formatted_price = product.formatted_price()
        product.formatted_final_price = product.formatted_final_price()
    return render(request, 'shop/shop.html', {'products': products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.formatted_price = product.formatted_price()
    product.formatted_final_price = product.formatted_final_price()
    return render(request, 'shop/product.html', {'product': product})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        messages.error(request, "تعداد نامعتبر است.")
        return redirect('product_detail', product_id=product.id)

    if quantity > product.stock:
        messages.error(request, f"موجودی کافی نیست! تنها {product.stock} عدد موجود است.")
        return redirect('product_detail', product_id=product.id)

    if str(product.id) in cart:
        cart[str(product.id)] += quantity
    else:
        cart[str(product.id)] = quantity

    request.session['cart'] = cart
    messages.success(request, f"{quantity} عدد از {product.name} به سبد خرید اضافه شد.")
    return redirect('shop')

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        item_total = product.final_price() * qty
        cart_items.append({
            'product': product,
            'quantity': qty,
            'item_total': item_total,
            'formatted_final_price': product.formatted_final_price(),
            'formatted_item_total': "{:,}".format(int(item_total)).replace(",", "/")
        })
        total += item_total

    formatted_total = "{:,}".format(int(total)).replace(",", "/") if total else "0"
    return render(request, 'shop/cart.html', {'cart_items': cart_items, 'formatted_total': formatted_total})

def checkout(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        cart = request.session.get('cart', {})

        if not cart:
            messages.error(request, "سبد خرید شما خالی است!")
            return redirect('cart')

        order = Order.objects.create(customer_name=name)

        for product_id, qty in cart.items():
            product = Product.objects.get(id=product_id)
            if qty > product.stock:
                messages.error(request, f"موجودی {product.name} کافی نیست!")
                order.delete()
                return redirect('cart')
            OrderItem.objects.create(order=order, product=product, quantity=qty)
            product.stock -= qty
            product.save()

        request.session['cart'] = {}
        return redirect('invoice', order_id=order.id)

    return render(request, 'shop/checkout.html')

def invoice_view(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.formatted_total = order.formatted_total_price()
    for item in order.items.all():
        item.product.formatted_final_price = item.product.formatted_final_price()
        item.formatted_total = item.formatted_total_price()
    return render(request, 'shop/invoice.html', {'order': order})