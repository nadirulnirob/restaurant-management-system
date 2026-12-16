from decimal import Decimal
from django.db import transaction
from django.db.models import Sum, Count
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from accounts.permissions import IsAdminRole, IsCustomerRole
from accounts.models import User
from .models import Category, FoodItem, RestaurantTable, CartItem, Order, OrderItem, Payment
from .serializers import (CategorySerializer, FoodSerializer, TableSerializer, CartSerializer,
                          OrderSerializer, CheckoutSerializer)

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

class AdminCategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class AdminCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class FoodListView(generics.ListAPIView):
    serializer_class = FoodSerializer
    permission_classes = [AllowAny]
    def get_queryset(self):
        qs = FoodItem.objects.filter(is_available=True).select_related("category")
        category = self.request.query_params.get("category")
        search = self.request.query_params.get("search")
        if category:
            qs = qs.filter(category_id=category)
        if search:
            qs = qs.filter(name__icontains=search)
        return qs

class FoodDetailView(generics.RetrieveAPIView):
    serializer_class = FoodSerializer
    permission_classes = [AllowAny]
    queryset = FoodItem.objects.filter(is_available=True).select_related("category")

class AdminFoodListCreateView(generics.ListCreateAPIView):
    queryset = FoodItem.objects.all().select_related("category")
    serializer_class = FoodSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class AdminFoodDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = FoodItem.objects.all().select_related("category")
    serializer_class = FoodSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class PublicTableListView(generics.ListAPIView):
    serializer_class = TableSerializer
    permission_classes = [AllowAny]
    queryset = RestaurantTable.objects.filter(status=RestaurantTable.Status.AVAILABLE).order_by("number")

class AdminTableListCreateView(generics.ListCreateAPIView):
    queryset = RestaurantTable.objects.all()
    serializer_class = TableSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class AdminTableDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = RestaurantTable.objects.all()
    serializer_class = TableSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class CartListCreateView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def get_queryset(self):
        return CartItem.objects.filter(customer=self.request.user).select_related("food", "food__category")
    def perform_create(self, serializer):
        food = serializer.validated_data["food"]
        item, created = CartItem.objects.get_or_create(
            customer=self.request.user, food=food, defaults={"quantity": serializer.validated_data.get("quantity", 1)}
        )
        if not created:
            item.quantity += serializer.validated_data.get("quantity", 1)
            item.save(update_fields=["quantity"])
        self._cart_item = item
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(self.get_serializer(self._cart_item).data, status=status.HTTP_201_CREATED)

class CartDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def get_queryset(self):
        return CartItem.objects.filter(customer=self.request.user).select_related("food", "food__category")

class OrderListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def get(self, request):
        orders = Order.objects.filter(customer=request.user).prefetch_related("items", "payment").order_by("-created_at")
        return Response(OrderSerializer(orders, many=True, context={"request": request}).data)
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart_items = list(CartItem.objects.filter(customer=request.user).select_related("food"))
        if not cart_items:
            return Response({"detail": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
        unavailable = [item.food.name for item in cart_items if not item.food.is_available]
        if unavailable:
            return Response({"detail": f"Currently unavailable: {', '.join(unavailable)}"}, status=400)
        with transaction.atomic():
            table = None
            table_id = serializer.validated_data.get("table_id")
            if table_id:
                table = RestaurantTable.objects.select_for_update().get(pk=table_id)
                if table.status != RestaurantTable.Status.AVAILABLE:
                    return Response({"detail": "Selected table is no longer available."}, status=400)
            locked_foods = {
                food.pk: food for food in FoodItem.objects.select_for_update().filter(
                    pk__in=[item.food_id for item in cart_items]
                )
            }
            unavailable_locked = [item.food.name for item in cart_items
                                  if item.food_id not in locked_foods or not locked_foods[item.food_id].is_available]
            if unavailable_locked:
                return Response({"detail": f"Currently unavailable: {', '.join(unavailable_locked)}"}, status=400)
            order = Order.objects.create(customer=request.user, table=table, notes=serializer.validated_data.get("notes", ""))
            total = Decimal("0.00")
            for cart_item in cart_items:
                food = locked_foods[cart_item.food_id]
                price = food.price
                OrderItem.objects.create(order=order, food=food, food_name=food.name,
                                         quantity=cart_item.quantity, unit_price=price)
                total += price * cart_item.quantity
            order.total_amount = total
            order.save(update_fields=["total_amount"])
            Payment.objects.create(order=order, method=serializer.validated_data["payment_method"])
            if table:
                table.status = RestaurantTable.Status.RESERVED
                table.save(update_fields=["status"])
            CartItem.objects.filter(customer=request.user).delete()
        order = Order.objects.prefetch_related("items").select_related("payment").get(pk=order.pk)
        return Response(OrderSerializer(order, context={"request": request}).data, status=status.HTTP_201_CREATED)

class AdminOrderListView(generics.ListAPIView):
    queryset = Order.objects.select_related("customer", "payment", "table").prefetch_related("items").order_by("-created_at")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class AdminOrderStatusView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]
    def patch(self, request, pk):
        try:
            order = Order.objects.select_related("table").get(pk=pk)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=404)
        new_status = request.data.get("status")
        valid = [choice[0] for choice in Order.Status.choices]
        if new_status not in valid:
            return Response({"status": ["Invalid order status."]}, status=400)
        order.status = new_status
        order.save(update_fields=["status"])
        if order.table and new_status in [Order.Status.COMPLETED, Order.Status.CANCELLED]:
            order.table.status = RestaurantTable.Status.AVAILABLE
            order.table.save(update_fields=["status"])
        return Response(OrderSerializer(order, context={"request": request}).data)

class PaymentView(APIView):
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def post(self, request, pk):
        try:
            payment = Payment.objects.select_related("order").get(order_id=pk, order__customer=request.user)
        except Payment.DoesNotExist:
            return Response({"detail": "Payment not found."}, status=404)
        method = request.data.get("method", payment.method)
        if method not in [choice[0] for choice in Payment.Method.choices]:
            return Response({"method": ["Invalid payment method."]}, status=400)
        payment.method = method
        # Simulated payment: customer confirms that the payment was made.
        payment.status = Payment.Status.PAID
        payment.paid_at = timezone.now()
        payment.save(update_fields=["method", "status", "paid_at"])
        return Response({"detail": "Payment marked as paid (simulation).", "payment": {
            "method": payment.method, "status": payment.status, "paid_at": payment.paid_at
        }})

class DashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]
    def get(self, request):
        today = timezone.localdate()
        orders = Order.objects.all()
        today_orders = orders.filter(created_at__date=today)
        sales = Payment.objects.filter(status=Payment.Status.PAID).aggregate(total=Sum("order__total_amount"))["total"] or Decimal("0.00")
        recent = orders.select_related("customer", "payment").prefetch_related("items").order_by("-created_at")[:8]
        return Response({
            "total_food_items": FoodItem.objects.count(),
            "total_categories": Category.objects.count(),
            "total_customers": User.objects.filter(role=User.Role.CUSTOMER).count(),
            "total_orders": orders.count(),
            "todays_orders": today_orders.count(),
            "total_sales": str(sales),
            "recent_orders": OrderSerializer(recent, many=True, context={"request": request}).data,
        })
