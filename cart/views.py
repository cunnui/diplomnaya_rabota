from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Cart, CartItem
from products.models import ProductVariant


def get_cart(request):
    return Cart.objects.get_or_create(user=request.user)[0]


def cart_payload(cart, message=''):
    return {'success': True, 'cart_count': sum(item.quantity for item in cart.items.all()), 'message': message}


@login_required
@require_POST
def add_to_cart(request, variant_id):
    cart = get_cart(request)
    variant = get_object_or_404(ProductVariant, id=variant_id)
    if variant.stock < 1:
        return JsonResponse({'success': False, 'message': 'Этот вариант товара закончился.'}, status=400)
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        variant=variant,
        defaults={'price': variant.product.price},
    )
    if not created and item.quantity < variant.stock:
        item.quantity += 1
        item.save()
    elif not created:
        return JsonResponse({'success': False, 'message': 'В корзине уже максимальное доступное количество.'}, status=400)
    return JsonResponse(cart_payload(cart, 'Товар добавлен в корзину'))


@login_required
@require_POST
def increase_quantity(request, item_id):
    cart = get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    if item.quantity < item.variant.stock:
        item.quantity += 1
        item.save()
    else:
        return JsonResponse({'success': False, 'message': 'Больше товара на складе нет.'}, status=400)
    return JsonResponse(cart_payload(cart))


@login_required
@require_POST
def decrease_quantity(request, item_id):
    cart = get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return JsonResponse(cart_payload(cart))


@login_required
def cart_detail(request):
    cart = get_cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart, 'items': cart.items.select_related('variant__product', 'variant__color', 'variant__size')})


@login_required
def cart_items(request):
    cart = get_cart(request)
    items = cart.items.select_related('variant__product', 'variant__color', 'variant__size')
    return render(request, 'cart/cart_items.html', {'cart': cart, 'items': items, 'total': cart.total_price})


@login_required
@require_POST
def remove_from_cart(request, variant_id):
    cart = get_cart(request)
    CartItem.objects.filter(cart=cart, variant_id=variant_id).delete()
    if request.headers.get('x-requested-with') != 'XMLHttpRequest':
        messages.success(request, 'Товар удалён из корзины.')
        return redirect('cart')
    return JsonResponse(cart_payload(cart))
