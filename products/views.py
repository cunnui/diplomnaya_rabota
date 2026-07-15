from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Avg, Q
from decimal import Decimal, InvalidOperation
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ProductPostForm, ReviewForm
from .models import Category, Color, Favorite, Product, ProductVariant, Review, Size, Slider


def product_list(request):
    return HttpResponse(''.join(f'<h2>{p.title}</h2><p>{p.price} сум</p><hr>' for p in Product.objects.all()))


def home(request):
    category_slug = request.GET.get('category')
    query = request.GET.get('q', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    sort = request.GET.get('sort', 'new')
    selected_category = get_object_or_404(Category, slug=category_slug) if category_slug else None
    products = Product.objects.all()
    if selected_category:
        products = products.filter(category=selected_category)
    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))
    try:
        min_price_value = Decimal(min_price) if min_price else None
    except InvalidOperation:
        min_price, min_price_value = '', None
    try:
        max_price_value = Decimal(max_price) if max_price else None
    except InvalidOperation:
        max_price, max_price_value = '', None
    if min_price_value is not None:
        products = products.filter(price__gte=min_price_value)
    if max_price_value is not None:
        products = products.filter(price__lte=max_price_value)
    ordering = {'price_asc': 'price', 'price_desc': '-price', 'name': 'title', 'new': '-created_at'}
    products = products.order_by(ordering.get(sort, '-created_at'))
    total_products = products.count()
    products = Paginator(products, 12).get_page(request.GET.get('page'))
    return render(request, 'home-page.html', {
        'sliders': Slider.objects.filter(is_active=True),
        'products': products,
        'selected_category': category_slug,
        'selected_category_obj': selected_category,
        'query': query,
        'min_price': min_price, 'max_price': max_price, 'sort': sort,
        'total_products': total_products,
        'favorite_ids': set(Product.objects.filter(favorite_entries__user=request.user).values_list('id', flat=True)) if request.user.is_authenticated else set(),
    })


def about(request): return render(request, 'about.html')
def order_info(request): return render(request, 'order_info.html')
def help_page(request): return render(request, 'help.html')
def delivery(request): return render(request, 'delivery.html')


@user_passes_test(lambda user: user.is_staff)
def product_create(request):
    form = ProductPostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            product = form.save()
            color_name = form.cleaned_data['color_name'].strip()
            size_name = form.cleaned_data['size_name'].strip()
            color, _ = Color.objects.get_or_create(name=color_name)
            size, _ = Size.objects.get_or_create(name=size_name)
            ProductVariant.objects.create(
                product=product, color=color, size=size, stock=form.cleaned_data['stock'],
            )
        messages.success(request, 'Товар опубликован и доступен в каталоге.')
        return redirect('product_detail', pk=product.pk)
    return render(request, 'products/product_form.html', {'form': form})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.select_related('user')
    return render(request, 'product_detail.html', {
        'product': product, 'images': product.images.all(),
        'variants': product.variants.select_related('color', 'size'),
        'colors': Color.objects.filter(productvariant__product=product).distinct(),
        'sizes': Size.objects.filter(productvariant__product=product).distinct(),
        'reviews': reviews, 'review_form': ReviewForm(),
        'average_rating': reviews.aggregate(value=Avg('rating'))['value'],
        'is_favorite': request.user.is_authenticated and Favorite.objects.filter(user=request.user, product=product).exists(),
    })


@login_required
@require_POST
def toggle_favorite(request, pk):
    product = get_object_or_404(Product, pk=pk)
    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if not created:
        favorite.delete()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'is_favorite': created})
    next_url = request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('product_detail', pk=product.pk)


@login_required
def favorites(request):
    return render(request, 'favorites.html', {'products': Product.objects.filter(favorite_entries__user=request.user).distinct()})


@login_required
@require_POST
def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ReviewForm(request.POST)
    if form.is_valid():
        Review.objects.update_or_create(user=request.user, product=product, defaults=form.cleaned_data)
        messages.success(request, 'Ваш отзыв сохранён.')
    else:
        messages.error(request, 'Проверьте данные отзыва.')
    return redirect('product_detail', pk=product.pk)
