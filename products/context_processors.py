from .models import Category


def store_context(request):
    data = {'categories': Category.objects.all(), 'cart_count': 0}
    if request.user.is_authenticated:
        try:
            data['cart_count'] = sum(item.quantity for item in request.user.cart.items.all())
        except AttributeError:
            pass
    return data
