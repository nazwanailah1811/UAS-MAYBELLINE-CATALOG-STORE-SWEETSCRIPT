from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

print("KEY ADA:", bool(DEEPSEEK_API_KEY))
print("PANJANG KEY:", len(DEEPSEEK_API_KEY) if DEEPSEEK_API_KEY else 0)

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

import json
import requests
import random
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Favorite, UserProfile, Checkout, ProductCategory

API_URL = "https://makeup-api.herokuapp.com/api/v1/products.json?brand=maybelline"
USD_TO_IDR = 16500

def format_rupiah(price):
    try:
        return "Rp {:,.0f}".format(float(price) * USD_TO_IDR).replace(",", ".")
    except:
        return "Harga Tidak Tersedia"

def enrich_products(products):
    for p in products:
        p['price_rupiah'] = format_rupiah(p.get('price'))
        if p.get('image_link'):
            p['image_link'] = p['image_link']
        elif p.get('api_featured_image'):
            p['image_link'] = p['api_featured_image']
        else:
            p['image_link'] = 'https://via.placeholder.com/300x300/FFE8F3/FF2D8A?text=No+Image'
    return products

def get_products_from_api():
    try:
        print("Mengambil data dari API...")

        response = requests.get(API_URL, timeout=20)

        if response.status_code == 200:
            products = response.json()

            if products:
                print("Data berhasil dari API")
                return enrich_products(products)

    except Exception as e:
        print("API ERROR:", str(e))

    try:
        print("Menggunakan products.json")

        json_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "products.json"
        )

        with open(json_path, "r", encoding="utf-8") as f:
            products = json.load(f)

        return enrich_products(products)

    except Exception as e:
        print("JSON ERROR:", str(e))

    return []

def home(request):
    products = get_products_from_api()
    search = request.GET.get('search')
    if search:
        products = [p for p in products if search.lower() in p['name'].lower()]
    return render(request, 'home.html', {'products': products})

def detail(request, id):
    products = get_products_from_api()
    product = next((p for p in products if p['id'] == id), None)
    return render(request, 'detail.html', {'product': product})

@login_required
def add_favorite(request, id):
    products = get_products_from_api()
    selected = next((p for p in products if p['id'] == id), None)
    if selected:
        Favorite.objects.get_or_create(
            user=request.user,
            product_id=selected['id'],
            defaults={
                'name': selected['name'],
                'image': selected.get('image_link', ''),
                'price': selected.get('price', '0'),
                'rating': selected.get('rating') or 0,
            }
        )
    return redirect('/favorite/')

@login_required
def favorite_page(request):
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'favorite.html', {'favorites': favorites})

@login_required
def delete_favorite(request, id):
    Favorite.objects.filter(id=id).delete()
    return redirect('/favorite/')

def register_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, 'Password tidak sama!')
            return render(request, 'register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username sudah digunakan!')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email sudah digunakan!')
            return render(request, 'register.html')

        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.get_or_create(user=user)
        login(request, user)
        return redirect('/')

    return render(request, 'register.html')

def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admin_dashboard')
            return redirect('home')
        else:
            messages.error(request, 'Username atau password salah!')
    return render(request, 'login.html')

def logout_page(request):
    logout(request)
    request.session.flush()
    return redirect('/login/')

@staff_member_required
def admin_dashboard(request):
    all_users = User.objects.all()
    all_orders = Checkout.objects.all().order_by('-id')
    total_orders = Checkout.objects.count()
    completed_orders = Checkout.objects.filter(status='Selesai')
    total_revenue = sum([o.total_price for o in completed_orders]) if completed_orders.exists() else 0
    pending_orders = Checkout.objects.filter(status='Pending').count()
    
    context = {
        'all_users': all_users,
        'all_orders': all_orders,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'total_users': all_users.count(),
        'total_admins': User.objects.filter(is_staff=True).count(),
        'total_favorites': Favorite.objects.count(),
        'username': request.user.username,
        'user_id': request.user.id,
    }
    return render(request, 'admin_dashboard.html', context)

@staff_member_required
def admin_products(request):
    products = get_products_from_api()
    search = request.GET.get('search')
    if search:
        products = [p for p in products if search.lower() in p['name'].lower()]
    return render(request, 'admin_products.html', {'products': products})

@staff_member_required
def admin_categories(request):
    categories = ProductCategory.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name')
        api_name = request.POST.get('api_name')
        if name:
            ProductCategory.objects.create(name=name, api_name=api_name)
            messages.success(request, 'Kategori berhasil ditambahkan!')
            return redirect('admin_categories')
    
    if not categories.exists():
        default_categories = [
            {'name': 'Foundation', 'api_name': 'foundation'},
            {'name': 'Lipstick', 'api_name': 'lipstick'},
            {'name': 'Mascara', 'api_name': 'mascara'},
            {'name': 'Eyeliner', 'api_name': 'eyeliner'},
            {'name': 'Eyeshadow', 'api_name': 'eyeshadow'},
            {'name': 'Blush', 'api_name': 'blush'},
            {'name': 'Bronzer', 'api_name': 'bronzer'},
            {'name': 'Nail Polish', 'api_name': 'nail_polish'},
        ]
        for cat in default_categories:
            ProductCategory.objects.get_or_create(name=cat['name'], api_name=cat['api_name'])
        categories = ProductCategory.objects.all()
    
    return render(request, 'admin_categories.html', {'categories': categories})

@staff_member_required
def admin_delete_category(request, cat_id):
    category = get_object_or_404(ProductCategory, id=cat_id)
    category.delete()
    messages.success(request, 'Kategori berhasil dihapus!')
    return redirect('admin_categories')

@staff_member_required
def admin_users_list(request):
    users = User.objects.all()
    return render(request, 'admin_users.html', {'users': users})

@staff_member_required
def admin_edit_user(request, user_id):
    user_to_edit = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        is_staff = request.POST.get('is_staff') == 'true'
        is_active = request.POST.get('is_active') == 'true'

        if User.objects.filter(username=username).exclude(id=user_id).exists():
            messages.error(request, 'Username sudah digunakan oleh akun lain!')
        else:
            user_to_edit.username = username
            user_to_edit.email = email
            user_to_edit.is_staff = is_staff
            user_to_edit.is_active = is_active
            user_to_edit.save()
            messages.success(request, f'Data user {username} berhasil diperbarui!')
            return redirect('admin_users_list')

    return render(request, 'admin_edit_user.html', {'user_to_edit': user_to_edit})

@staff_member_required
def admin_delete_user(request, user_id):
    user_to_delete = get_object_or_404(User, id=user_id)
    if user_to_delete == request.user:
        messages.error(request, 'Kamu tidak bisa menghapus akun kamu sendiri yang sedang digunakan!')
    else:
        username = user_to_delete.username
        user_to_delete.delete()
        messages.success(request, f'User {username} berhasil dihapus dari sistem.')
    return redirect('admin_users_list')

@staff_member_required
def admin_orders(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        order = get_object_or_404(Checkout, id=order_id)
        order.status = new_status
        order.save()
        messages.success(request, f"Status Pesanan #{order.id} berhasil diperbarui menjadi {new_status}.")
        return redirect('admin_orders')
    
    orders = Checkout.objects.all().order_by('-id')
    return render(request, 'admin_orders.html', {'orders': orders})

@staff_member_required
def admin_update_order_status(request, order_id):
    if request.method == 'POST':
        status_baru = request.POST.get('status')
        order = get_object_or_404(Checkout, id=order_id)
        order.status = status_baru
        order.save()
        messages.success(request, f'Status pesanan #{order.id} berhasil diubah menjadi "{status_baru}"!')
    return redirect('admin_orders')

@staff_member_required
def admin_favorites(request):
    favorites = Favorite.objects.all().order_by('-created_at')
    return render(request, 'admin_favorites.html', {'favorites': favorites})

@staff_member_required
def admin_reports(request):
    orders = Checkout.objects.all()
    total_orders = orders.count()
    total_revenue = sum([o.total_price for o in orders if o.status == 'Selesai'])
    pending_orders = orders.filter(status='Pending').count()
    processing_orders = orders.filter(status='Diproses').count()
    completed_orders = orders.filter(status='Selesai').count()
    cancelled_orders = orders.filter(status='Batal').count()
    
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth
    monthly_data = Checkout.objects.filter(status='Selesai').annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(total=Sum('total_price')).order_by('month')
    
    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'monthly_data': monthly_data,
    }
    return render(request, 'admin_reports.html', context)

@login_required
def account_page(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    context = {
        'user': request.user,
        'profile': profile,
    }
    return render(request, 'account.html', context)

@login_required
def edit_profil_page(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        request.user.first_name = request.POST.get('fullname', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()

        profile.phone = request.POST.get('phone', '')
        profile.gender = request.POST.get('gender', '')
        profile.birthdate = request.POST.get('birthdate') or None
        profile.address = request.POST.get('address', '')
        profile.city = request.POST.get('city', '')

        if request.FILES.get('avatar'):
            profile.avatar = request.FILES['avatar']

        profile.save()
        messages.success(request, 'Profil berhasil diperbarui!')
        return redirect('/account/')

    context = {
        'user': request.user,
        'profile': profile,
    }
    return render(request, 'profil.html', context)

def kategori_page(request):
    products = get_products_from_api()
    active_filter = request.GET.get('filter', 'Semua')
    search_query = request.GET.get('search', '').strip()

    categories = ProductCategory.objects.filter(is_active=True)
    
    if not categories.exists():
        default_categories = [
            {'name': 'Foundation', 'api_name': 'foundation'},
            {'name': 'Lipstick', 'api_name': 'lipstick'},
            {'name': 'Mascara', 'api_name': 'mascara'},
            {'name': 'Eyeliner', 'api_name': 'eyeliner'},
            {'name': 'Eyeshadow', 'api_name': 'eyeshadow'},
            {'name': 'Blush', 'api_name': 'blush'},
            {'name': 'Bronzer', 'api_name': 'bronzer'},
            {'name': 'Nail Polish', 'api_name': 'nail_polish'},
        ]
        for cat in default_categories:
            ProductCategory.objects.get_or_create(name=cat['name'], api_name=cat['api_name'])
        categories = ProductCategory.objects.filter(is_active=True)

    filtered_products = []
    if active_filter != 'Semua':
        selected_category = categories.filter(name=active_filter).first()
        if selected_category and selected_category.api_name:
            for product in products:
                product_type = (product.get('product_type') or '').lower()
                if product_type == selected_category.api_name.lower():
                    if not search_query or search_query.lower() in product.get('name', '').lower():
                        filtered_products.append(product)
    else:
        if search_query:
            filtered_products = [p for p in products if search_query.lower() in p.get('name', '').lower()]
        else:
            filtered_products = products[:30]

    return render(request, 'kategori.html', {
        'categories': [{'display': c.name, 'api_name': c.api_name} for c in categories],
        'products': filtered_products,
        'active_filter': active_filter,
        'search_query': search_query,
        'format_rupiah': format_rupiah,
    })

def keranjang_page(request):
    cart = request.session.get('cart', [])
    context = {
        'title': 'Keranjang Belanja',
        'is_cart_page': True,
        'cart_count': len(cart),
        'usd_to_idr': USD_TO_IDR,
    }
    return render(request, 'keranjang.html', context)

def save_cart(request):
    if request.method == 'POST':
        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body)
                cart_data = data.get('cart', '[]')
            else:
                cart_data = request.POST.get('cart', '[]')

            if isinstance(cart_data, str):
                cart = json.loads(cart_data)
            else:
                cart = cart_data

            request.session['cart'] = cart
            request.session.modified = True

            if request.user.is_authenticated:
                try:
                    profile = UserProfile.objects.get(user=request.user)
                    profile.cart_data = cart
                    profile.save()
                except:
                    pass

            return JsonResponse({'ok': True, 'cart': cart, 'status': 'success'})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e), 'status': 'error'})
    return JsonResponse({'ok': False, 'error': 'Method not allowed'}, status=405)

def get_cart(request):
    try:
        cart = request.session.get('cart', [])
        if request.user.is_authenticated:
            try:
                profile = UserProfile.objects.get(user=request.user)
                if hasattr(profile, 'cart_data') and profile.cart_data:
                    profile_cart = profile.cart_data
                    if isinstance(profile_cart, list) and len(profile_cart) > 0 and len(cart) == 0:
                        cart = profile_cart
                        request.session['cart'] = cart
            except:
                pass
        return JsonResponse({'status': 'success', 'cart': cart})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e), 'cart': []}, status=400)

@login_required
def checkout(request):
    cart = request.session.get('cart', [])
    subtotal_rupiah = 0
    
    for item in cart:
        try:
            price_val = item.get('price', 0)
            if isinstance(price_val, str):
                price_val = float(price_val)
            # Jika harga sudah dalam Rupiah ( > 10000 ), gunakan langsung
            if price_val > 10000:
                harga_rupiah = price_val
            else:
                harga_rupiah = price_val * USD_TO_IDR
            qty = int(item.get('qty', 1))
            item_total = harga_rupiah * qty
            subtotal_rupiah += item_total
            item['price_rupiah'] = f"Rp {item_total:,.0f}".replace(',', '.')
        except Exception as e:
            continue

    ongkir = 15000
    total_rupiah = subtotal_rupiah + ongkir

    alamat_terpilih = request.session.get("alamat_terpilih", None)
   
    print(f"✅ Alamat terpilih di checkout: {alamat_terpilih}")

    context = {
        'cart_items': cart,
        'subtotal': f"Rp {subtotal_rupiah:,.0f}".replace(',', '.') if subtotal_rupiah > 0 else "Rp 0",
        'subtotal_numeric': subtotal_rupiah,
        'ongkir': ongkir,
        'total': f"Rp {total_rupiah:,.0f}".replace(',', '.') if total_rupiah > 0 else "Rp 0",
        'total_numeric': total_rupiah,
        'alamat_terpilih': alamat_terpilih,  # ✅ PASTIKAN INI TERKIRIM
        'usd_to_idr': USD_TO_IDR,
    }
    return render(request, 'checkout.html', context)

@login_required
def checkout_process(request):
    if request.method == 'POST':
        try:
            p_name = request.POST.get('product_name', 'Produk Maybelline')
            t_price = request.POST.get('total_price', 0)
            payment_method = request.POST.get('payment_method', 'gopay')
            
            # ✅ AMBIL CART DARI SESSION
            cart = request.session.get('cart', [])
            
            print("=== CHECKOUT PROCESS DEBUG ===")
            print(f"User: {request.user.username}")
            print(f"Cart: {cart}")
            print(f"Total dari form: {t_price}")

            calculated_total = 0
            product_image = ''
            product_names = []

            for item in cart:
                try:
                    harga = float(item.get('price', 0))
                    qty = int(item.get('qty', 1))
                    
                    # Cek jika harga sudah dalam Rupiah
                    if harga > 10000:
                        harga_idr = harga
                    else:
                        harga_idr = harga * 16500
                    
                    item_total = harga_idr * qty
                    calculated_total += item_total
                    
                    if not product_image:
                        product_image = item.get('img', '') or item.get('image_link', '')
                    product_names.append(item.get('name', 'Produk Maybelline'))
                except Exception as e:
                    print(f"❌ Error item: {e}")
                    continue

            final_total = int(calculated_total) if calculated_total > 0 else int(float(t_price))
            final_product_name = ", ".join(product_names[:3]) if product_names else p_name

            if not product_image:
                product_image = 'https://via.placeholder.com/100x100/FFE8F3/FF2D8A?text=Produk'

            # ✅ SIMPAN KE DATABASE
            checkout = Checkout.objects.create(
                user=request.user,
                product_name=final_product_name,
                product_image=product_image,
                total_price=final_total,
                status='Pending'
            )
            
            print(f"✅ Pesanan berhasil dibuat! ID: {checkout.id}")

            # ✅ KOSONGKAN CART
            request.session['cart'] = []
            request.session['payment_method'] = payment_method
            request.session['order_id'] = checkout.id
            request.session['last_order_total'] = final_total
            request.session['alamat_terpilih'] = None
            request.session.modified = True

            return JsonResponse({
                'status': 'success',
                'order_id': checkout.id,
                'total': final_total,
                'payment_method': payment_method
            })
            
        except Exception as e:
            print(f"❌ Checkout error: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

def tambah_alamat(request):
    if request.method == "POST":
        alamat_baru = {
            "nama": request.POST.get("nama"),
            "telepon": request.POST.get("telepon"),
            "alamat": request.POST.get("alamat"),
            "provinsi": request.POST.get("provinsi"),
            "kota": request.POST.get("kota"),
            "kecamatan": request.POST.get("kecamatan"),
            "kode_pos": request.POST.get("kode_pos"),
        }

        daftar_alamat = request.session.get("daftar_alamat", [])
        daftar_alamat.append(alamat_baru)
        request.session["daftar_alamat"] = daftar_alamat
        request.session.modified = True
        
        messages.success(request, "Alamat berhasil ditambahkan!")
        return redirect("/alamat-pengiriman/")
    
    return render(request, "tambah_alamat.html")


def alamat_pengiriman(request):
    if request.method == "POST":
        alamat_index = request.POST.get("alamat_terpilih")
        daftar_alamat = request.session.get("daftar_alamat", [])
        
        if alamat_index is not None:
            try:
                index = int(alamat_index)
                if 0 <= index < len(daftar_alamat):
                    alamat_data = daftar_alamat[index]
                    alamat_data["id"] = index
                    request.session["alamat_terpilih"] = alamat_data
                    request.session.modified = True
                    return redirect("/checkout/")
                else:
                    messages.error(request, "Alamat tidak valid!")
            except (ValueError, TypeError):
                messages.error(request, "Terjadi kesalahan!")
        else:
            messages.error(request, "Silakan pilih alamat terlebih dahulu!")
        
        return redirect("/alamat-pengiriman/")

    daftar_alamat = request.session.get("daftar_alamat", [])
    alamat_terpilih = request.session.get("alamat_terpilih", None)
    
    context = {
        "daftar_alamat": daftar_alamat,
        "alamat_terpilih": alamat_terpilih,
    }
    return render(request, "alamat_pengiriman.html", context)

@login_required
def pembayaran_page(request):
    method = request.GET.get('method', 'gopay')
    total_url = request.GET.get('total') or request.GET.get('total_price') or request.GET.get('amount') or '0'
    cart = request.session.get('cart', [])

    total_clean = str(total_url).replace('Rp', '').replace('.', '').replace(',', '').replace(' ', '').strip()
    try:
        total_pembayaran = int(total_clean)
    except:
        total_pembayaran = 0

    if total_pembayaran > 20000000:
        total_pembayaran = total_pembayaran // 10

    nama_produk = "Produk Maybelline"
    foto_produk_url = ""

    if cart:
        item_strings = []
        foto_produk_url = cart[0].get('img') or cart[0].get('image_link') or 'https://via.placeholder.com/150'
        for item in cart:
            nama_item = item.get('name', 'Produk')
            qty_item = item.get('qty', 1)
            item_strings.append(f"{nama_item} (x{qty_item})")
        nama_produk = ", ".join(item_strings)

    context = {
        'method': method,
        'order_id': 'MBL' + str(random.randint(10000, 99999)),
        'total_pembayaran': total_pembayaran,
        'nama_produk': nama_produk,
    }
    return render(request, 'pembayaran.html', context)
def hapus_alamat(request, index):
    if request.method == 'POST':
        daftar_alamat = request.session.get("daftar_alamat", [])
        if 0 <= index < len(daftar_alamat):
            del daftar_alamat[index]
            request.session["daftar_alamat"] = daftar_alamat
            request.session.modified = True
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})

def edit_alamat(request, index):
    if request.method == 'POST':
        data = json.loads(request.body)
        daftar_alamat = request.session.get("daftar_alamat", [])
        if 0 <= index < len(daftar_alamat):
            daftar_alamat[index] = {
                "nama": data.get("nama"),
                "telepon": data.get("telepon"),
                "alamat": data.get("alamat"),
                "provinsi": data.get("provinsi"),
                "kota": data.get("kota"),
                "kecamatan": data.get("kecamatan"),
                "kode_pos": data.get("kode_pos"),
            }
            request.session["daftar_alamat"] = daftar_alamat
            request.session.modified = True
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})

def success_page(request):
    payment_method = request.GET.get('method', request.session.get('payment_method', 'gopay'))
    order_id = request.session.get('order_id', 'MBL' + str(random.randint(10000, 99999)))
    total = request.GET.get('total', 0)
    context = {
        'payment_method': payment_method,
        'order_id': order_id,
        'total': total,
        'thankyou_message': 'Terima kasih sudah berbelanja di Maybelline!'
    }
    return render(request, 'success.html', context)

@login_required
def tracking_page(request, order_id=None):
    """Halaman tracking pesanan"""
    if order_id:
        order = get_object_or_404(Checkout, id=order_id, user=request.user)
        context = {
            'order_id': f"MBL{order.id}",
            'status': order.status,
            'product_name': order.product_name,
            'total_price': order.total_price,
            'order_date': order.created_at.strftime('%d %B %Y, %H:%M'),
            'alamat': request.session.get('alamat_terpilih', {}).get('street', 'Alamat tidak tersedia'),
        }
    else:
        # Data dummy jika tidak ada order_id
        context = {
            'order_id': 'MBL' + str(random.randint(10000, 99999)),
            'status': 'Dikirim',
            'product_name': 'Produk Maybelline',
            'total_price': 184785,
            'order_date': '17 Juni 2026, 14:30',
            'alamat': 'Jl. Ir. H. Juanda No 15, Sidodadi, Samarinda',
        }
    
    return render(request, 'tracking.html', context)

@login_required
def pesanan_page(request):
    daftar_pesanan = Checkout.objects.filter(user=request.user).order_by('-created_at')

    print(f"=== PESANAN PAGE DEBUG ===")
    print(f"User: {request.user.username}")
    print(f"Jumlah pesanan: {daftar_pesanan.count()}")
    for order in daftar_pesanan:
        print(f"  - ID: {order.id}, Status: {order.status}, Total: {order.total_price}")
    
    return render(request, "pesanan.html", {"daftar_pesanan": daftar_pesanan})
    
@login_required
def get_user_points(request):
    profile = UserProfile.objects.get(user=request.user)
    return JsonResponse({'points': profile.points})

@login_required
def api_user_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'points': profile.points if hasattr(profile, 'points') else 50,
            'avatar': profile.avatar.url if profile.avatar else None,
            'is_authenticated': True,
        })
    except UserProfile.DoesNotExist:
        # Buat profile jika belum ada
        profile = UserProfile.objects.create(user=request.user, points=50)
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'points': 50,
            'avatar': None,
            'is_authenticated': True,
        })

@staff_member_required
def api_order_detail(request, order_id):
    order = get_object_or_404(Checkout, id=order_id)
    items = [{
        'name': order.product_name,
        'price': order.total_price,
        'quantity': 1,
        'image': order.product_image or 'https://via.placeholder.com/50'
    }]
    return JsonResponse({
        'order_id': order.id,
        'customer_name': order.user.username,
        'customer_email': order.user.email,
        'order_date': order.created_at.strftime('%d/%m/%Y %H:%M'),
        'order_status': order.status,
        'items': items,
        'total': order.total_price,
    })

@login_required
def batal_pesanan(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Checkout, id=order_id, user=request.user)
        if order.status in ['Pending', 'Diproses']:
            order.status = 'Batal'
            order.save()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})

@login_required
def pengaturan_page(request):
    profile = UserProfile.objects.get(user=request.user)
    context = {
        'user': request.user,
        'profile': profile,
    }
    return render(request, 'pengaturan.html', context)

@login_required
def metode_pembayaran_page(request):
    return render(request, 'metode_pembayaran.html')

@login_required
def bantuan_page(request):
    return render(request, 'bantuan.html')

@login_required
def hubungi_page(request):
    return render(request, 'hubungi.html')

@login_required
def bantuan_dukungan_page(request):
    return render(request, 'bantuan_dukungan.html')

@login_required
def tentang_page(request):
    return render(request, 'tentang.html')

@login_required
def change_password(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        if request.user.check_password(old_password):
            request.user.set_password(new_password)
            request.user.save()
            return JsonResponse({'success': True})
        return JsonResponse({'success': False, 'error': 'Password lama salah'})

@login_required
def change_email(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        new_email = data.get('email')
        request.user.email = new_email
        request.user.save()
        return JsonResponse({'success': True})

@login_required
def delete_account(request):
    if request.method == 'POST':
        request.user.delete()
        return JsonResponse({'success': True})

@login_required
def clear_user_data(request):
    if request.method == 'POST':
        Checkout.objects.filter(user=request.user).delete()
        Favorite.objects.filter(user=request.user).delete()
        return JsonResponse({'success': True})

def ai_assistant(request):

    answer = ""

    if request.method == "POST":

        question = request.POST.get("question")

        try:

            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {
                        "role": "system",
                        "content": """
                        Kamu adalah AI Beauty Assistant untuk toko kosmetik Maybelline.
                        Bantu pengguna memilih produk, menjelaskan fungsi makeup,
                        skincare, warna lipstik, foundation, mascara, dan tips kecantikan.
                        Jawab dalam Bahasa Indonesia.
                        """
                    },
                    {
                        "role": "user",
                        "content": question
                    }
                ]
            )

            answer = response.choices[0].message.content

        except Exception as e:
            print("FULL ERROR =", repr(e))
            answer = f"Error: {str(e)}"

    return render(
        request,
        'ai_assistant.html',
        {
            'answer': answer
        }
    )