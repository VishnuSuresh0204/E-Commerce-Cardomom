from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .models import *
from .models import *
from django.db.models import Q
from django.contrib import messages

# Auth Views
# Auth Views
def register_user(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        # usertype is fixed as 'user'
        
        # Additional fields
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        if not Login.objects.filter(username=username).exists():
            user = Login.objects.create_user(username=username, email=email, password=password, user_type='user', view_password=password)
            user.save()
            Customer.objects.create(login=user, name=name, email=email, phone=phone, address=address)
            return redirect('/login/')
        else:
            msg = "Username already exists"
    return render(request, 'register_user.html', {'msg': msg})

def register_farmer(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        # usertype is fixed as 'farmer'
        
        # Additional fields
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        
        if not Login.objects.filter(username=username).exists():
            user = Login.objects.create_user(username=username, email=email, password=password, user_type='farmer', view_password=password)
            user.save()
            Farmer.objects.create(login=user, name=name, email=email, phone=phone, address=address, is_approved=False)
            return redirect('/login/')
        else:
            msg = "Username already exists"
    return render(request, 'register_farmer.html', {'msg': msg})

def login_view(request):
    msg = ""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.user_type == 'farmer':
                try:
                    farmer = Farmer.objects.get(login=user)
                    if farmer.is_approved:
                        login(request, user)
                        request.session['fid'] = farmer.id
                        return redirect('/farmer_home')
                    else:
                        msg = "Farmer not approved by admin"
                except Farmer.DoesNotExist:
                     msg = "Farmer profile not found"

            elif user.user_type == 'user':
                try:
                    customer = Customer.objects.get(login=user)
                    login(request, user)
                    request.session['cid'] = customer.id
                    return redirect('/user_home')
                except Customer.DoesNotExist:
                    msg = "Customer profile not found"
            
            elif user.user_type == 'admin':
                login(request, user)
                return redirect('/admin_home/')
        else:
            msg = "Invalid credentials"
    return render(request, 'login.html', {'msg': msg})



# General View
def index(request):
    return render(request, 'index.html')

def user_index(request):
    return render(request, 'USER/index.html')

def farmer_index(request):
    return render(request, 'FARMER/index.html')

def admin_index(request):
    return render(request, 'ADMIN/index.html')

def view_products(request):
    categories = Category.objects.all()
    cat_id = request.GET.get('category_id')
    if cat_id:
        products = Product.objects.filter(category_id=cat_id)
    else:
        products = Product.objects.all()
    return render(request, 'USER/view_products.html', {'categories': categories, 'products': products})

# User Views
def add_to_wishlist(request):
    if 'cid' in request.session:
        pid = request.GET.get('id')
        product = Product.objects.get(id=pid)
        customer = Customer.objects.get(id=request.session['cid'])
        Wishlist.objects.get_or_create(user=customer, product=product)
        return redirect('/wishlist')
    return redirect('/login')

def view_wishlist(request):
    if 'cid' in request.session:
        customer = Customer.objects.get(id=request.session['cid'])
        wishlist_items = Wishlist.objects.filter(user=customer)
        return render(request, 'USER/wishlist.html', {'wishlist_items': wishlist_items})
    return redirect('/login')

def remove_wishlist(request):
    if 'cid' in request.session:
        pid = request.GET.get('id')
        customer = Customer.objects.get(id=request.session['cid'])
        Wishlist.objects.filter(user=customer, product_id=pid).delete()
        return redirect('/wishlist')
    return redirect('/login')

def add_to_cart(request):
    if 'cid' in request.session:
        pid = request.GET.get('id')
        product = Product.objects.get(id=pid)
        customer = Customer.objects.get(id=request.session['cid'])
        cart_item, created = Cart.objects.get_or_create(user=customer, product=product)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        # Remove from wishlist if added to cart
        Wishlist.objects.filter(user=customer, product=product).delete()
        
        return redirect('/cart')
    return redirect('/login')

def view_cart(request):
    if 'cid' in request.session:
        customer = Customer.objects.get(id=request.session['cid'])
        cart_items = Cart.objects.filter(user=customer)
        total = 0
        for item in cart_items:
            total += item.quantity * item.product.category.price
        return render(request, 'USER/cart.html', {'cart_items': cart_items, 'total': total})
    return redirect('/login')

def remove_cart(request):
    if 'cid' in request.session:
        cid = request.GET.get('id')
        Cart.objects.get(id=cid).delete()
        return redirect('/cart')
    return redirect('/login')

def update_cart(request):
    if 'cid' in request.session:
        if request.method == 'POST':
            cart_id = request.POST.get('cart_id')
            quantity = int(request.POST.get('quantity'))
            cart_item = Cart.objects.get(id=cart_id)
            cart_item.quantity = quantity
            cart_item.save()
        return redirect('/cart')
    return redirect('/login')


def checkout(request):
    if 'cid' in request.session:
        customer = Customer.objects.get(id=request.session['cid'])
        cart_items = Cart.objects.filter(user=customer)

        total = 0
        for item in cart_items:
            # calculate per-item total
            item.item_total = item.quantity * item.product.category.price
            total += item.item_total

        return render(
            request,
            'USER/payment.html',
            {
                'cart_items': cart_items,
                'total': total
            }
        )

    return redirect('/login')

def place_order(request):
    if 'cid' in request.session:
        # Ideally check for POST and successful payment here
        customer = Customer.objects.get(id=request.session['cid'])
        cart_items = Cart.objects.filter(user=customer)
        # Convert to list to avoid issues when deleting items during iteration
        items_to_process = list(cart_items)
        
        orders_placed = False
        
        for item in items_to_process:
            # Refresh product to get latest stock
            item.product.refresh_from_db()
            
            if item.product.quantity >= item.quantity:
                Order.objects.create(
                    user=customer,
                    product=item.product,
                    quantity=item.quantity,
                    status='pending'
                )
                # Decrement and save
                item.product.quantity -= item.quantity
                item.product.save()
                
                item.delete()  # Clear cart item
                orders_placed = True
            else:
                messages.error(request, f"Product {item.product.description} is out of stock (Available: {item.product.quantity})")
        
        if orders_placed:
            messages.success(request, "Order placed successfully!")
            
        return redirect('/my_orders')
    return redirect('/login')

def my_orders(request):
    if 'cid' in request.session:
        customer = Customer.objects.get(id=request.session['cid'])
        orders = Order.objects.filter(user=customer).order_by('-created_at')
        return render(request, 'USER/my_orders.html', {'orders': orders})
    return redirect('/login')

# Admin Views
def admin_index(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        return render(request, 'ADMIN/index.html')
    return redirect('/login')

def view_users(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        users = Customer.objects.all()
        return render(request, 'ADMIN/view_users.html', {'users': users})
    return redirect('/login')

def view_farmers(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        farmers = Farmer.objects.all()
        return render(request, 'ADMIN/view_farmers.html', {'farmers': farmers})
    return redirect('/login')

def approve_farmer(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        fid = request.GET.get('id')
        farmer = Farmer.objects.get(id=fid)
        farmer.is_approved = True
        farmer.save()
        return redirect('/view_farmers')
    return redirect('/login')


def reject_farmer(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        fid = request.GET.get('id')
        farmer = Farmer.objects.get(id=fid)
        farmer.is_approved = False
        farmer.save()
        return redirect('/view_farmers')
    return redirect('/login')


def view_categories(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        categories = Category.objects.all()
        return render(request, 'ADMIN/view_categories.html', {'categories': categories})
    return redirect('/login')

def add_category(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        if request.method == 'POST':
            name = request.POST.get('name')
            price = request.POST.get('price')
            image = request.FILES.get('image')

            Category.objects.create(
                name=name,
                price=price,
                image=image
            )
            return redirect('/view_categories')

        return render(request, 'ADMIN/add_category.html')
    return redirect('/login')


def delete_category(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        cid = request.GET.get('id')
        Category.objects.filter(id=cid).delete()
        return redirect('/view_categories')
    return redirect('/login')


def edit_category(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        cid = request.GET.get('id')
        category = Category.objects.get(id=cid)
        if request.method == 'POST':
            category.name = request.POST.get('name')
            category.price = request.POST.get('price')
            if request.FILES.get('image'):
                category.image = request.FILES.get('image')
            category.save()
            return redirect('/view_categories')
        return render(request, 'ADMIN/edit_category.html', {'category': category})
    return redirect('/login')


# Farmer Views
def add_product(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])
        if farmer.is_approved:
            categories = Category.objects.all()
            if request.method == 'POST':
                cat_id = request.POST.get('category')
                qty = request.POST.get('quantity')
                desc = request.POST.get('description')
                
                cat = Category.objects.filter(id=cat_id).first()
                if cat:
                    Product.objects.create(category=cat, farmer=farmer, quantity=qty, description=desc)
                    return redirect('/manage_products')
                    
            return render(request, 'FARMER/add_product.html', {'categories': categories})
        return redirect('/index')
    return redirect('/login')

def manage_products(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])
        products = Product.objects.filter(farmer=farmer)
        return render(request, 'FARMER/manage_products.html', {'products': products})
    return redirect('/login')

def view_requests(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])
        # Get orders for this farmer's products
        orders = Order.objects.filter(product__farmer=farmer)
        return render(request, 'FARMER/view_requests.html', {'orders': orders})
    return redirect('/login')

def accept_request(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])

        order_id = request.GET.get('id')  # ✅ GET id from query string

        if order_id:
            order = Order.objects.filter(id=order_id).first()

            if order:
                if order.product.farmer == farmer:
                    if order.status == 'pending':
                        order.status = 'accepted'
                        order.save()

            return redirect('/view_requests')

        return redirect('/index')

    return redirect('/login')





def edit_product(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])
        pid = request.GET.get('id')
        product = Product.objects.filter(id=pid, farmer=farmer).first()
        
        if not product:
            return redirect('/manage_products')

        categories = Category.objects.all()

        if request.method == 'POST':
            cat_id = request.POST.get('category')
            qty = request.POST.get('quantity')
            desc = request.POST.get('description')
            
            cat = Category.objects.filter(id=cat_id).first()
            if cat:
                product.category = cat
                product.quantity = qty
                product.description = desc
                product.save()
                return redirect('/manage_products')
                
        return render(request, 'FARMER/edit_product.html', {'product': product, 'categories': categories})
    return redirect('/login')

def delete_product(request):
    if 'fid' in request.session:
        farmer = Farmer.objects.get(id=request.session['fid'])
        pid = request.GET.get('id')
        Product.objects.filter(id=pid, farmer=farmer).delete()
        return redirect('/manage_products')
    return redirect('/login')
