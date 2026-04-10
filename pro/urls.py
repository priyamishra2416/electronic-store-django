"""
URL configuration for pro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path
from app1 import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    # your existing URL patterns
]

urlpatterns = [

    path('admin/', admin.site.urls),
    path('',views.index, name='home'),
    path('about-us/',views.about_us, name='about-us'),
    path('index/',views.index, name='index'),
    path('base/',views.base, name='base'),
    path('blog-grid/',views.blog_grid, name='blog-grid'),
    path('compare/',views.compare, name='compare'),
    path("grid-product/", views.grid_product, name="grid-product"),
    path("grid-product/category/<int:category_id>/", views.grid_product, name="grid-product-by-category"),
    path('wishlist/',views.wishlist, name='wishlist'),
    path('shopping_cart/', views.shopping_cart, name="shopping_cart"),
    path('contactus/',views.contactus, name='contact'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.Logout, name='logout'),
    path('detail/<int:id>/', views.detail, name='detail'),
    path('cart/add/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/item/<int:item_id>/update/', views.update_cart_item, name='update_cart_item'),
    path('cart/item/<int:item_id>/remove/', views.remove_cart_item, name='remove_cart_item'),
    path('checkout/', views.checkout, name='checkout'),
    path('verify-payment/', views.verify_payment, name='verify_payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('payment-failed/<int:order_id>/', views.payment_failed, name='payment_failed'),
    path('list-product/', views.list_product, name='list_product'),
   



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
