from django.urls import path
from .views import (
    ProductListView, ProductDetailView, ProductCreateView,
    ProductUpdateView, ProductDeleteView,
    ReviewCreateView, ReviewUpdateView, ReviewDeleteView, UnmoderatedReviewListView,
)

app_name = 'product'

urlpatterns = [
    path('', ProductListView.as_view(), name='list'),
    path('product/add/', ProductCreateView.as_view(), name='create'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='detail'),
    path('product/<int:pk>/edit/', ProductUpdateView.as_view(), name='update'),
    path('product/<int:pk>/delete/', ProductDeleteView.as_view(), name='delete'),
    path('product/<int:pk>/review/add/', ReviewCreateView.as_view(), name='review_create'),
    path('reviews/unmoderated/', UnmoderatedReviewListView.as_view(), name='review_unmoderated'),
    path('review/<int:pk>/edit/', ReviewUpdateView.as_view(), name='review_update'),
    path('review/<int:pk>/delete/', ReviewDeleteView.as_view(), name='review_delete'),
]
