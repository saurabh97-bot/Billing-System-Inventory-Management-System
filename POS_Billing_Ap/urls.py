"""
URL configuration for POS_Billing project.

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

from django.urls import path
from .views import *

urlpatterns = [
    path('',Homepage),
    path('category_list',category_list,name='category_list'),
    path('category/delete/<int:pk>/', delete_category, name='delete_category'),
    path('product_list',product_list,name='product_list'),
    path('products/delete/<int:pk>/', delete_product, name='delete_product'),
    path('POS',POS,name='POS'),
    path('Sales',Sales),
    path('get-sale-details/<int:sale_id>/', get_sale_details, name='get_sale_details'),
]
