from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from cart.views import get_cart
from products.models import ProductVariant
from .forms import CheckoutForm
from .models import OrderItem


@login_required
def checkout(request):
    cart = get_cart(request)
    items = cart.items.select_related('variant__product')
    if not items.exists():
        messages.info(request, 'Корзина пока пуста.')
        return redirect('home')
    form = CheckoutForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            locked_items = list(items)
            locked_variants = {
                variant.pk: variant
                for variant in ProductVariant.objects.select_for_update().filter(pk__in=[item.variant_id for item in locked_items])
            }
            unavailable = [item for item in locked_items if item.quantity > locked_variants[item.variant_id].stock]
            if unavailable:
                names = ', '.join(item.variant.product.title for item in unavailable)
                messages.error(request, f'Недостаточно товара на складе: {names}. Проверьте корзину.')
                return redirect('cart')
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            for item in locked_items:
                variant = locked_variants[item.variant_id]
                OrderItem.objects.create(order=order, variant=variant, price=item.price, quantity=item.quantity)
                variant.stock -= item.quantity
                variant.save(update_fields=('stock',))
            cart.items.all().delete()
        messages.success(request, f'Заказ №{order.pk} успешно оформлен.')
        return redirect('orders')
    return render(request, 'orders/checkout.html', {'form': form, 'items': items, 'cart': cart})


@login_required
def order_list(request):
    return render(request, 'orders/list.html', {'orders': request.user.orders.prefetch_related('items__variant__product')})
