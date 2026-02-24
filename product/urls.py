from django.urls import path
from .view.product_view import ProductListCreateView, ProductDetailView, ProductRestoreView

urlpatterns = [
    path('products/', ProductListCreateView.as_view(), name='product-list-create'),
    #path('products/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    #path('products/<int:pk>/restore/', ProductRestoreView.as_view(), name='product-restore'),
    path('products/<pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('products/<pk>/restore/', ProductRestoreView.as_view(), name='product-restore'),
    
]


