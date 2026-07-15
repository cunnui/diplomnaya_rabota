from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import AdminCreateForm, ProfileForm, RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Аккаунт создан. Добро пожаловать!')
        return redirect('home')
    return render(request, 'accounts/register.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('home')


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Данные профиля обновлены.')
        return redirect('profile')
    return render(request, 'accounts/profile.html', {
        'form': form,
        'favorites_count': request.user.favorites.count(),
        'orders_count': request.user.orders.count(),
        'recent_orders': request.user.orders.prefetch_related('items')[:3],
    })
# мог бы и context спользовать

@user_passes_test(lambda user: user.is_superuser)
def admin_users(request):
    form = AdminCreateForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, f'Администратор {user.username} создан.')
        return redirect('admin_users')
    return render(request, 'accounts/admin_users.html', {
        'form': form,
        'admins': User.objects.filter(is_staff=True).order_by('username'),
    })
