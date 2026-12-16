from django.urls import path
from .views import (
    CategoryListView, AdminCategoryListCreateView, AdminCategoryDetailView,
    FoodListView, FoodDetailView, AdminFoodListCreateView, AdminFoodDetailView,
    AdminTableListCreateView, AdminTableDetailView, PublicTableListView, CartListCreateView, CartDetailView,
    OrderListCreateView, AdminOrderListView, AdminOrderStatusView, PaymentView, DashboardView
)

urlpatterns = [
    path("categories/", CategoryListView.as_view()),
    path("admin/categories/", AdminCategoryListCreateView.as_view()),
    path("admin/categories/<int:pk>/", AdminCategoryDetailView.as_view()),
    path("foods/", FoodListView.as_view()),
    path("foods/<int:pk>/", FoodDetailView.as_view()),
    path("admin/foods/", AdminFoodListCreateView.as_view()),
    path("admin/foods/<int:pk>/", AdminFoodDetailView.as_view()),
    path("public-tables/", PublicTableListView.as_view()),
    path("admin/tables/", AdminTableListCreateView.as_view()),
    path("admin/tables/<int:pk>/", AdminTableDetailView.as_view()),
    path("cart/", CartListCreateView.as_view()),
    path("cart/<int:pk>/", CartDetailView.as_view()),
    path("orders/", OrderListCreateView.as_view()),
    path("orders/<int:pk>/payment/", PaymentView.as_view()),
    path("admin/orders/", AdminOrderListView.as_view()),
    path("admin/orders/<int:pk>/status/", AdminOrderStatusView.as_view()),
    path("dashboard/", DashboardView.as_view()),
]
