"""
URL configuration for shop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from myapp import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('products/', views.view_products),
    path('wishlist/', views.view_wishlist),
    path('wishlist/add/', views.add_to_wishlist),
    path('wishlist/remove/', views.remove_wishlist),
    path('cart/', views.view_cart),
    path('cart/add/', views.add_to_cart),
    path('cart/remove/', views.remove_cart),
    path('cart/update/', views.update_cart),
    path('checkout/', views.checkout),
    path('order/place/', views.place_order),
    path('my_orders/', views.my_orders),

    #admin
    path('admin_home/', views.admin_index),
    path('view_users/', views.view_users),
    path('view_farmers/', views.view_farmers),
    path('approve_farmer/', views.approve_farmer),
    path('reject_farmer/', views.reject_farmer),
    path('view_categories/', views.view_categories),
    path('add_category/', views.add_category),
    path('edit_category/', views.edit_category),
    path('delete_category/', views.delete_category),


    path('', views.index),
    path('user_register/', views.register_user),
    path('farmer_register/', views.register_farmer),
    path('login/', views.login_view),
    
    path('user_home/', views.user_index),
    path('farmer_home/', views.farmer_index),
    
    # Farmer
    path('add_product/', views.add_product),
    path('manage_products/', views.manage_products),
    path('view_requests/', views.view_requests),
    path('accept_req/', views.accept_request),
    path('edit_product/', views.edit_product),
    path('delete_product/', views.delete_product),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
