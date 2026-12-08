"""
URL configuration for inventory_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth.views import (
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from inventory.home import home
from inventory.dashboard import dashboard
from inventory.ledger import ledger, ledger_bill
from inventory.movements import inward, movement, outward
from inventory.stock import stock
from inventory.auth_views import login_view, register

urlpatterns = [
    path('', home, name='home'),
    path('home.html', home, name='home-html'),
    path('dashboard/', dashboard, name='dashboard'),
    path('stock/', stock, name='stock'),
    path('ledger/', ledger, name='ledger'),
    path(
        'ledger/bill/<str:direction>/<int:document_id>/',
        ledger_bill,
        name='ledger_bill',
    ),
    path('movement/', movement, name='movement'),
    path('inward/', inward, name='inward'),
    path('outward/', outward, name='outward'),
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path(
        'forgot-password/',
        PasswordResetView.as_view(
            template_name='inventory/password_reset_form.html',
            email_template_name='inventory/password_reset_email.html',
            subject_template_name='inventory/password_reset_subject.txt',
            success_url='/forgot-password/done/',
        ),
        name='password_reset',
    ),
    path(
        'forgot-password/done/',
        PasswordResetDoneView.as_view(template_name='inventory/password_reset_done.html'),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        PasswordResetConfirmView.as_view(
            template_name='inventory/password_reset_confirm.html',
            success_url='/reset/complete/',
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/complete/',
        PasswordResetCompleteView.as_view(template_name='inventory/password_reset_complete.html'),
        name='password_reset_complete',
    ),
    path('admin/', admin.site.urls),
    path('api/', include('inventory.urls')),
    path('api/auth/token/', obtain_auth_token, name='api-token'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
