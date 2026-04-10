from .models import Cart, Category


def global_store_data(request):
    cart_count = 0

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).order_by('id').first()
        if cart:
            cart_count = sum(item.quantity for item in cart.items.all())

    return {
        'cart_count': cart_count,
        'nav_categories': Category.objects.all()[:4],
    }
