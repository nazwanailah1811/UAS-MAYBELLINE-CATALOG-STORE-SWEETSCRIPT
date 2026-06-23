from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # Admin
    path('dashboard-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard-admin/products/', views.admin_products, name='admin_products'),
    path('dashboard-admin/categories/', views.admin_categories, name='admin_categories'),
    path('dashboard-admin/categories/delete/<int:cat_id>/', views.admin_delete_category, name='admin_delete_category'),
    path('dashboard-admin/users/', views.admin_users_list, name='admin_users_list'),
    path('dashboard-admin/users/edit/<int:user_id>/', views.admin_edit_user, name='admin_edit_user'),
    path('dashboard-admin/users/delete/<int:user_id>/', views.admin_delete_user, name='admin_delete_user'),
    path('dashboard-admin/orders/', views.admin_orders, name='admin_orders'),
    path('dashboard-admin/orders/update/<int:order_id>/', views.admin_update_order_status, name='admin_update_order_status'),
    path('dashboard-admin/favorites/', views.admin_favorites, name='admin_favorites'),
    path('dashboard-admin/reports/', views.admin_reports, name='admin_reports'),
    
    # API
    path('api/user-profile/', views.api_user_profile, name='api_user_profile'),
    path('api/order-detail/<int:order_id>/', views.api_order_detail, name='api_order_detail'),
    
    # Main
    path('', views.home, name='home'),
    path('detail/<int:id>/', views.detail, name='detail'),
    path('add-favorite/<int:id>/', views.add_favorite, name='add_favorite'),
    path('favorite/', views.favorite_page, name='favorite_page'),
    path('delete-favorite/<int:id>/', views.delete_favorite, name='delete_favorite'),
    path('register/', views.register_page, name='register_page'),
    path('login/', views.login_page, name='login_page'),
    path('logout/', views.logout_page, name='logout_page'),  # ✅ SUDAH BENAR
    path('account/', views.account_page, name='account_page'),
    path('profil/edit/', views.edit_profil_page, name='edit_profil_page'),
    
    # Cart
    path('keranjang/', views.keranjang_page, name='keranjang'),
    path('keranjang/save/', views.save_cart, name='save_cart'),
    path('keranjang/get/', views.get_cart, name='get_cart'),
    
    # Category
    path('kategori/', views.kategori_page, name='kategori_page'),
    
    # Checkout & Address
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/process/', views.checkout_process, name='process_checkout'),
    path('tambah-alamat/', views.tambah_alamat, name='tambah_alamat'),
    path('alamat-pengiriman/', views.alamat_pengiriman, name='alamat_pengiriman'),
    path('hapus-alamat/<int:index>/', views.hapus_alamat, name='hapus_alamat'),
    path('edit-alamat/<int:index>/', views.edit_alamat, name='edit_alamat'),
    path('pembayaran/', views.pembayaran_page, name='pembayaran'),
    path('success/', views.success_page, name='success'),
    
    # Orders
    path('tracking/<int:order_id>/', views.tracking_page, name='tracking_detail'),
    path('tracking/', views.tracking_page, name='tracking'),
    path('pesanan/', views.pesanan_page, name='pesanan'),
    path('pesanan/batal/<int:order_id>/', views.batal_pesanan, name='batal_pesanan'),
    
    # Points
    path('get-user-points/', views.get_user_points, name='get_user_points'),
    
    # Settings
    path('pengaturan/', views.pengaturan_page, name='pengaturan_page'),
    path('metode-pembayaran/', views.metode_pembayaran_page, name='metode_pembayaran_page'),
    path('bantuan/', views.bantuan_page, name='bantuan_page'),
    path('tentang/', views.tentang_page, name='tentang_page'),
    path('hubungi/', views.hubungi_page, name='hubungi_page'),
    path('bantuan-dukungan/', views.bantuan_dukungan_page, name='bantuan_dukungan_page'),
    
    # Account settings
    path('change-password/', views.change_password, name='change_password'),
    path('change-email/', views.change_email, name='change_email'),
    path('delete-account/', views.delete_account, name='delete_account'),
    path('clear-user-data/', views.clear_user_data, name='clear_user_data'),
    
    # AI
    path('ai/', views.ai_assistant, name='ai_assistant'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)