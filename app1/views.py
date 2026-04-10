from django.http import HttpResponse
from app1.models import Contact
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
from django.conf import settings
from django.db.models import Count, Q

from .models import *
import razorpay

# from django.shortcuts import render

# Create your views here.
def index(request):
    query = request.GET.get('q', '').strip()
    all_products = Items.objects.select_related('cat_name').filter(is_published=True)
    products = all_products

    if query:
        products = products.filter(item_name__icontains=query)

    context = {
        'products': products,
        'query': query,
        'featured_products': all_products[:8],
        'new_arrivals': all_products.order_by('-id')[:4],
        'categories': Category.objects.all()[:6],
    }
    return render(request, 'index.html', context)
def base(request):
    return render(request,'base.html')
def about_us(request):
    return render(request,'about-us.html')
def blog_grid(request):
      return render(request,'blog-grid.html')

def _get_user_cart(user):
    cart = Cart.objects.filter(user=user).order_by('id').first()
    if cart:
        return cart
    return Cart.objects.create(user=user)


def _get_cart_items_and_total(user):
    cart = _get_user_cart(user)
    cart_items = cart.items.select_related('product').all()
    cart_total = sum(item.subtotal for item in cart_items)
    return cart, cart_items, cart_total


@login_required(login_url='login')
def checkout(request):
    cart, cart_items, cart_total = _get_cart_items_and_total(request.user)
    razorpay_key_id = getattr(settings, 'RAZORPAY_KEY_ID', 'rzp_test_your_key_id')
    razorpay_key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', 'rzp_test_your_key_secret')

    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('shopping_cart')

    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not name or not email or not phone or not address:
            messages.error(request, "All checkout fields are required.")
            context = {
                'cart_items': cart_items,
                'cart_total': cart_total,
                'form_data': request.POST,
                'razorpay_key_id': razorpay_key_id,
                'cart': cart,
            }
            return render(request, 'checkout.html', context)

        client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))

        try:
            razorpay_order = client.order.create({
                'amount': int(cart_total * 100),
                'currency': 'INR',
                'payment_capture': 1,
            })
        except Exception:
            messages.error(request, "Unable to start Razorpay payment. Please try again.")
            context = {
                'cart_items': cart_items,
                'cart_total': cart_total,
                'form_data': request.POST,
                'razorpay_key_id': razorpay_key_id,
                'cart': cart,
            }
            return render(request, 'checkout.html', context)

        order = Order.objects.create(
            user=request.user,
            name=name,
            email=email,
            phone=phone,
            address=address,
            total_amount=cart_total,
            payment_status='Pending',
            razorpay_order_id=razorpay_order['id'],
        )

        context = {
            'cart_items': cart_items,
            'cart_total': cart_total,
            'form_data': request.POST,
            'razorpay_key_id': razorpay_key_id,
            'razorpay_order_id': razorpay_order['id'],
            'razorpay_amount': int(cart_total * 100),
            'order': order,
            'open_razorpay': True,
            'cart': cart,
        }
        return render(request, 'checkout.html', context)

    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'razorpay_key_id': razorpay_key_id,
        'cart': cart,
    }
    return render(request, 'checkout.html', context)


@login_required(login_url='login')
@require_POST
def verify_payment(request):
    razorpay_key_id = getattr(settings, 'RAZORPAY_KEY_ID', 'rzp_test_your_key_id')
    razorpay_key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', 'rzp_test_your_key_secret')

    order = get_object_or_404(Order, id=request.POST.get('order_db_id'), user=request.user)

    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    if not razorpay_payment_id or not razorpay_order_id or not razorpay_signature:
        messages.error(request, "Payment verification failed. Missing Razorpay response data.")
        return redirect('payment_failed', order_id=order.id)

    client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))

    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature,
        })
    except Exception:
        messages.error(request, "Payment verification failed.")
        return redirect('payment_failed', order_id=order.id)

    if order.razorpay_order_id != razorpay_order_id:
        messages.error(request, "Payment verification failed due to order mismatch.")
        return redirect('payment_failed', order_id=order.id)

    order.razorpay_payment_id = razorpay_payment_id
    order.razorpay_signature = razorpay_signature
    order.payment_status = 'Paid'
    order.save()

    _get_user_cart(request.user).items.all().delete()
    return redirect('payment_success', order_id=order.id)


@login_required(login_url='login')
def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user, payment_status='Paid')
    return render(request, 'success.html', {'order': order})


@login_required(login_url='login')
def payment_failed(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.payment_status = 'Failed'
    order.save(update_fields=['payment_status'])
    return render(request, 'failed.html', {'order': order})
 

def compare(request):
    return render(request,'compare.html')


def _attach_rating_stars(products):
    for product in products:
        product.full_stars = range(product.rating)
        product.empty_stars = range(5 - product.rating)


def grid_product(request, category_id=None):
    categories = Category.objects.annotate(
        published_count=Count('products', filter=Q(products__is_published=True))
    )
    products = Items.objects.select_related('cat_name').filter(is_published=True)
    selected_category = None

    if category_id is not None:
        selected_category = get_object_or_404(Category, id=category_id)
        products = products.filter(cat_name_id=category_id)

    _attach_rating_stars(products)

    context = {
        'i': categories,
        'p': products,
        'categories': categories,
        'products': products,
        'selected_category': selected_category,
    }
    return render(request,'grid-product.html',context)

def wishlist(request):
     wishlist_items = Items.objects.select_related('cat_name').filter(is_published=True)[:4]
     return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})


def list_product(request):
      
    i = Category.objects.all()
    p = Items.objects.select_related('cat_name').filter(is_published=True)

    _attach_rating_stars(p)
    context={
        'i':i,
        'p':p
    }

    return render(request,'list-product.html',context)

@login_required(login_url='login')
def shopping_cart(request):
    cart, cart_items, total = _get_cart_items_and_total(request.user)
    context = {
        'cart': cart,
        'c': cart_items,
        'total': total,
        'grand_total': total,
    }

    return render(request, 'shopping_cart.html', context)

def logout(request):
    return render(request,'logout.html')

def detail(request,id):
    s1 = get_object_or_404(Items.objects.select_related('cat_name'), id=id, is_published=True)
   
    rating = int(s1.rating)
    s1.full_stars=range(rating)
    s1.empty_stars=range(5-rating)

    context = {

        's1': s1,      
    }
    return render(request,'detail.html',context)


@require_POST
def add_to_cart(request, id):
    if not request.user.is_authenticated:
        return redirect(f"/login/?next=/detail/{id}/")

    product = get_object_or_404(Items, id=id, is_published=True)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    quantity = max(1, quantity)

    cart = _get_user_cart(request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if created:
        cart_item.quantity = quantity
    else:
        cart_item.quantity += quantity

    cart_item.save()
    messages.success(request, f"{product.item_name} added to cart.")
    return redirect('shopping_cart')


@login_required(login_url='login')
@require_POST
def update_cart_item(request, item_id):
    cart = _get_user_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity < 1:
        cart_item.delete()
        messages.success(request, "Item removed from cart.")
    else:
        cart_item.quantity = quantity
        cart_item.save(update_fields=['quantity'])
        messages.success(request, "Cart updated successfully.")

    return redirect('shopping_cart')


@login_required(login_url='login')
@require_POST
def remove_cart_item(request, item_id):
    cart = _get_user_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('shopping_cart')



def contactus(request):
    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message = request.POST.get('message', '').strip()

        if not name or not email or not message:
            messages.error(request, "All fields are required.")
            return render(request, 'contact.html', {'form_data': request.POST})

        Contact.objects.create(
            FName=name,
            Email=email,
            PhoneNumber=0,
            Comment=message,
        )
        messages.success(request, "Message sent successfully.")
        return redirect('contact')

    return render(request, 'contact.html')


# registration 

# def register(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         # email=request.POST['email']
#         # fname = request.POST['fname']
#         # lname = request.POST['lname']
#         password = request.POST['password']
       

#         myuser = User.objects.create_user(
#             username=username,
#             password=password

#         )

#         myuser.save()

#         messages.error(request, "Account created successfully")
#         return redirect('/login/')
#     return render(request, 'register.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not username or not email or not password:
            messages.error(request, "All fields are required.")
            return render(request, "register.html", {'form_data': request.POST})

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, "register.html", {'form_data': request.POST})

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered.")
            return render(request, "register.html", {'form_data': request.POST})

        try:
            validate_password(password)
        except ValidationError as exc:
            for error in exc.messages:
                messages.error(request, error)
            return render(request, "register.html", {'form_data': request.POST})

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully. Please log in.")
        return redirect('login')

    return render(request, "register.html")


#login

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        next_url = request.POST.get('next') or request.GET.get('next') or '/'

        if not username or not password:
            messages.error(request, "Username and password are required.")
            return render(request, 'login.html', {'next': next_url})

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}.")
            return redirect(next_url)

        messages.error(request, "Invalid username or password.")
        return render(request, 'login.html', {'next': next_url})

    return render(request, 'login.html', {'next': request.GET.get('next', '')})

 
#logout

@require_POST
def Logout(request):
    auth_logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')


