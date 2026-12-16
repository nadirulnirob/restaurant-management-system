from decimal import Decimal
from rest_framework import serializers
from .models import Category, FoodItem, RestaurantTable, CartItem, Order, OrderItem, Payment

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class FoodSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    image_url = serializers.SerializerMethodField()
    class Meta:
        model = FoodItem
        fields = ("id", "name", "description", "image", "image_url", "category", "category_name",
                  "price", "is_available", "created_at", "updated_at")
    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None
    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantTable
        fields = "__all__"

class CartSerializer(serializers.ModelSerializer):
    food_detail = FoodSerializer(source="food", read_only=True)
    food_id = serializers.PrimaryKeyRelatedField(source="food", queryset=FoodItem.objects.filter(is_available=True), write_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta:
        model = CartItem
        fields = ("id", "food_id", "food_detail", "quantity", "subtotal")
    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta:
        model = OrderItem
        fields = ("id", "food", "food_name", "quantity", "unit_price", "subtotal")

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ("method", "status", "paid_at")

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payment = PaymentSerializer(read_only=True)
    customer_name = serializers.CharField(source="customer.username", read_only=True)
    class Meta:
        model = Order
        fields = ("id", "order_number", "customer", "customer_name", "table", "status",
                  "total_amount", "created_at", "notes", "items", "payment")

class CheckoutSerializer(serializers.Serializer):
    payment_method = serializers.ChoiceField(choices=Payment.Method.choices, default=Payment.Method.CASH)
    table_id = serializers.IntegerField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    def validate_table_id(self, value):
        if value is None:
            return value
        from .models import RestaurantTable
        try:
            table = RestaurantTable.objects.get(pk=value)
        except RestaurantTable.DoesNotExist:
            raise serializers.ValidationError("Selected table does not exist.")
        if table.status != RestaurantTable.Status.AVAILABLE:
            raise serializers.ValidationError("Selected table is not available.")
        return value
