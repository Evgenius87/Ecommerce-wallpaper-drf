"""Order management views for the ArtDealer project.

This module contains API views for handling orders, including order creation, retrieval,
and PDF generation. It provides endpoints for quick and regular orders,
as well as checking and listing user orders.

Classes:
    QuickOrderView: Handles the creation of quick orders.
    OrderView: Manages the creation of regular orders with additional details.
    OrderCheckView: Allows authenticated users to retrieve their specific order.
    OrdersView: Lists all orders for an authenticated user.
    CreatePDFView: Generates and serves a PDF version of an order.

Example:
    - To create a quick order, send a `POST` request to:
        http://localhost:8000/api/v1/orders/quick-order/

    - To create a regular order, use the endpoint:
        http://localhost:8000/api/v1/orders/

    - To retrieve an order (authenticated users only):
        http://localhost:8000/api/v1/orders/<order_id>/

    - To download an order PDF:
        http://localhost:8000/api/v1/orders/<order_id>/pdf/
"""
import uuid

from decimal import Decimal

from django.http import HttpResponse
from django.template.loader import get_template
from django.views import View
from drf_spectacular.utils import extend_schema, OpenApiResponse,OpenApiExample,OpenApiParameter
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from weasyprint import HTML
from django.contrib.auth import get_user_model

from api.v1.orders.models.models import Order, OrderItem, Delivery, Additional
from api.v1.orders.services.sending_messages import get_order_event_manager
from api.v1.orders.serializers.order_serializers import (
    OrderQuickSerializer,
    OrderSerializer,
)
from api.v1.orders.custom_parsers.request_parser import CustomMultipartParser
from api.v1.promocodes.services.promocode_services import update_promo_code_usage, get_promo_code
from api.v1.images.models.models import Images
from api.v1.storage.actions.upload_action import upload_file

User = get_user_model()
event_manager = get_order_event_manager()

@extend_schema(
    summary="Create a Quick Order",
    description="Creates a quick order with a list of order items.",
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "metadata": {"type": "string", "example": '{"phone": "+123456789"}'},
                "order_items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "product_fk": {"type": "integer", "example": 1}
                        },
                    },
                },
            },
            "required": ["order_items"],
        }
    },
    responses={201: OrderQuickSerializer},
    examples=[
        OpenApiExample(
            "Quick Order Example",
            summary="Example request for a quick order",
            value={
                "metadata": {"phone": "+123456789"},
                "order_items": [{"product_fk": 1}],
            },
            request_only=True,
        )
    ],
)
class QuickOrderView(generics.CreateAPIView):
    """
    Handles quick order creation without additional delivery details.
    """

    queryset = Order.objects.all()
    serializer_class = OrderQuickSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        """Processes a quick order request and saves order items.

        Args:
            request (HttpRequest): The incoming HTTP request containing order data.

        Returns:
            Response: A response with created order data and status 201.
        """
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        order_items_data = validated_data.pop("order_items")

        if request.user.is_authenticated:
            validated_data["user_fk"] = request.user
        validated_data["is_quick_order"] = True
        if "payment_type" not in validated_data:
            validated_data["payment_type"] = Order.PaymentType.FULL

        order = Order.objects.create(**validated_data)
        for order_item_data in order_items_data:
            OrderItem.objects.create(order_fk=order, **order_item_data)
        event_manager.manager.notify(order=order, request=request)
        response_serializer = self.serializer_class(instance=order)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Create an Order",
    description="Creates an order with delivery details, customer metadata, and order items.",
    request={
        "multipart/form-data": {
            "type": "object",
            "properties": {
                "metadata": {
                    "type": "object",
                    "example": '{"first_name": "John", "last_name": "Doe", "email": "john@example.com", "phone": "+123456789"}',
                    "description": "JSON-encoded customer metadata",
                },
                "delivery_fk": {
                    "type": "object",
                    "example": '{"delivery_city_np": "Kyiv", "delivery_department_np": "Warehouse #23"}',
                    "description": "JSON-encoded delivery details",
                },
                "comment": {
                    "type": "object",
                    "example": "Please deliver after 5 PM",
                },
                "payment_type": {
                    "type": "string",
                    "enum": ["full", "partial"],
                    "example": "full",
                    "description": "Payment type: 'full' for full payment, 'partial' for partial payment.",
                },
                "promo_code": {
                    "type": "string",
                    "example": "966m0",
                    "description": "Payment type: 'full' for full payment, 'partial' for partial payment.",
                },
                "order_items": {
                    "type": "object",
                    "example": '''[
                        {
                            "is_divided_into_rolls": true,
                            "width": 1.2,
                            "additional": {
                                "is_premium": true,
                                "is_with_glue": true,
                                "is_covering_varnish": true
                            },
                            "height": 2.5,
                            "price": 100.50,
                            "texture_fk": 1,
                            "quantity": 5,
                            "crop_image": "file",
                            "area": 3,
                            "custom_image": "file",
                            "service_city": "Lviv",
                            "custom_color": "Blue",
                            "product_fk": 2,
                            "is_size_with_margin": true
                        }
                    ]''',
                    "description": "JSON-encoded list of order items. Crop and custom images should be uploaded separately.",
                },
                "order_items[0][crop_image]": {
                    "type": "string",
                    "format": "binary",
                    "description": "Optional crop image for the first order item",
                },
                "order_items[0][custom_image]": {
                    "type": "string",
                    "format": "binary",
                    "description": "Custom uploaded image for the first order item",
                },
            },
            "required": ["metadata", "delivery_fk", "order_items"],
        }
    },
    responses={201: OrderSerializer},
    examples=[
        OpenApiExample(
            "Order Example",
            summary="Example request for an order",
            value={
                "metadata": '{"first_name": "John", "last_name": "Doe", "email": "john@example.com", "phone": "+123456789"}',
                "delivery_fk": '{"delivery_city_np": "Kyiv", "delivery_department_np": "Warehouse #23"}',
                "comment": "Please deliver after 5 PM",
                "payment_type": "full",
                "promo_code": {
                    "type": "string",
                    "example": "SAVE20",
                    "description": "Optional promo code to apply discount",
                },
                "order_items": '''[
                    {
                        "is_divided_into_rolls": true,
                        "width": "1.2m",
                        "additional": {
                            "is_premium": true,
                            "is_with_glue": true,
                            "is_covering_varnish": true
                        },
                        "height": "2.5m",
                        "price": "100.50",
                        "texture_fk": 1,
                        "quantity": 5,
                        "crop_image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                        "area": "3m²",
                        "custom_image": "file",
                        "service_city": "Lviv",
                        "custom_color": "Blue",
                        "product_fk": 42,
                        "is_size_with_margin": true
                    }
                ]''',
            },
            request_only=True,
        )
    ],
)
class OrderView(generics.CreateAPIView):
    """
    Handles standard order creation with delivery and additional details.
    """
    parser_classes = [CustomMultipartParser]
    queryset = Order.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = OrderSerializer

    def post(self, request, *args, **kwargs):
        """Processes a standard order request with delivery details."""
        promo_code = request.data.get('promo_code')
        promo_code_obj = None

        if promo_code:
            promo_code_obj = get_promo_code(promo_code=promo_code)

        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        order_items_data = validated_data.pop("order_items")
        delivery_data = validated_data.pop("delivery_fk")
        validated_data.pop("promo_code", None)

        delivery = Delivery.create_by_delivery_data(delivery_data)
        validated_data["delivery_fk"] = delivery
        if request.user.is_authenticated:
            validated_data["user_fk"] = request.user
        validated_data["is_quick_order"] = False
        if promo_code_obj:
            validated_data["promo_code_fk"] = promo_code_obj

        order = Order.create_by_order_data(validated_data)
        additional_items = []

        for item_data in order_items_data:
            additional_data = item_data.pop("additional")
            crop_image = item_data.pop("crop_image", None)
            custom_image = item_data.pop("custom_image", None)

            image_file = crop_image or custom_image
            image_field_name = "crop_image" if crop_image else "custom_image"

            if image_file:
                file_url = upload_file(file=image_file)
                file_extension = image_file.content_type.split("/")[-1]
                image_name = f"{uuid.uuid4().hex[:12]}.{file_extension}"

                image_obj = Images.objects.create(
                    name=image_name,
                    url=file_url,
                    type=file_extension,
                    size=image_file.size
                )
                item_data[image_field_name] = image_obj

            order_item = OrderItem.objects.create(order_fk=order, **item_data)
            additional_items.append(Additional(order_item_fk=order_item, **additional_data))

        Additional.objects.bulk_create(additional_items)
        response_data = self.serializer_class(instance=order).data

        if promo_code_obj:
            update_promo_code_usage(promo_code_obj, request.user)
            response_data["promo_code_applied"] = promo_code
        #send notification to manager
        event_manager.manager.notify(order=order, request=request)

        return Response(response_data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Retrieve order details",
    description="""
    Retrieves detailed information about a specific order for the authenticated user.
    Returns either a full order response or a quick order response depending on the order type.
    """,
    parameters=[
        {
            "name": "id",
            "type": "integer",
            "in": "path",
            "description": "Order ID",
            "required": True
        }
    ],
    responses={
        200: OrderSerializer,
        401: OpenApiResponse(
            description="Authentication credentials were not provided or are invalid"
        ),
        403: OpenApiResponse(
            description="The authenticated user does not have permission to access this order"
        ),
        404: OpenApiResponse(
            description="Order not found"
        )
    },
    tags=["orders"]
)
class OrderCheckView(generics.RetrieveAPIView):
    """
    Allows authenticated users to retrieve their specific order details.
    """
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = "id"

    def get_serializer_class(self):
        """
        Returns appropriate serializer based on order type.
        """
        order = self.get_object()
        if order.is_quick_order:
            return OrderQuickSerializer
        return OrderSerializer

    def get_queryset(self):
        """
        Filters orders to only those belonging to the authenticated user.
        """
        user_fk = self.request.user.pk
        queryset = Order.objects.filter(user_fk=user_fk).order_by("-created_at")
        return queryset


@extend_schema(
    summary="Retrieve a list of orders",
    description="Returns a paginated list of orders belonging to the authenticated user.",
    parameters=[
        OpenApiParameter(
            name="page",
            description="Page number for pagination",
            required=False,
            type=int,
        ),
        OpenApiParameter(
            name="page_size",
            type=int,
            location=OpenApiParameter.QUERY,
            description="Number of items per page",
            required=False
        )
    ],
    responses={
        200: OrderSerializer(many=True),
        401: OpenApiResponse(
            description="Authentication credentials were not provided or are invalid"
        ),
        403: OpenApiResponse(
            description="The authenticated user does not have permission to access orders"
        )
               },
)
class OrdersView(generics.ListAPIView):
    """
    Lists all orders associated with the authenticated user.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Filters and returns orders belonging to the authenticated user.
        """
        user_fk = self.request.user.pk
        return Order.objects.filter(user_fk=user_fk).order_by("-created_at")
        # to find orders by email
        # email = self.request.user.email
        # return Order.objects.filter(metadata__email=email).order_by("-created_at")


class CreatePDFView(View):
    """
    Generates a PDF file containing order details.
    Supports toggling customer data visibility via query parameter.

    Query Parameters:
        - show_customer_data (bool): Whether to include customer contact information in PDF
    """
    @staticmethod
    def get(request, *args, **kwargs):
        """Generates and returns a PDF of an order.

        Args:
            request (HttpRequest): The incoming request object.
            *args: Additional positional arguments.
            **kwargs: Additional keyword arguments containing order_id.

        Returns:
            HttpResponse: PDF file as a downloadable response.
        """
        try:
            order_id = kwargs.get("order_id")
            if not order_id:
                return HttpResponse("Order ID is required", status=400)

            # Get the order with related data
            order = Order.objects.select_related(
                'delivery_fk',
                'user_fk',
                'promo_code_fk'
            ).prefetch_related(
                'order_items__product_fk',
                'order_items__texture_fk',
                'order_items__crop_image',
                'order_items__custom_image',
                'order_items__additional'
            ).get(id=order_id)

            # Check if customer data should be shown
            show_customer_data = request.GET.get('show_customer_data', 'true').lower() == 'true'

            # Prepare context for template
            context = {
                'order': order,
                'show_customer_data': show_customer_data,
                'order_items': order.order_items.all(),
            }

            # Get customer data from metadata or user_fk
            if show_customer_data:
                # Спочатку намагаємося взяти з metadata
                metadata = order.metadata or {}

                customer_first_name = metadata.get('first_name', '—')
                customer_last_name = metadata.get('last_name', '—')
                customer_phone = metadata.get('phone', '—')
                customer_email = metadata.get('email', '—')

                # Якщо в metadata немає даних і є user_fk, беремо з user_fk
                if order.user_fk:
                    if customer_first_name == '—':
                        customer_first_name = getattr(order.user_fk, 'first_name', '—')
                    if customer_last_name == '—':
                        customer_last_name = getattr(order.user_fk, 'last_name', '—')
                    if customer_phone == '—':
                        customer_phone = getattr(order.user_fk, 'phone', '—')
                    if customer_email == '—':
                        customer_email = getattr(order.user_fk, 'email', '—')

                context.update({
                    'customer_first_name': customer_first_name,
                    'customer_last_name': customer_last_name,
                    'customer_phone': customer_phone,
                    'customer_email': customer_email,
                })
            else:
                # Set default values when customer data is hidden
                context.update({
                    'customer_first_name': '—',
                    'customer_last_name': '—',
                    'customer_phone': '—',
                    'customer_email': '—',
                })

            # Render HTML template
            template = get_template("orders/order_pdf.html")
            html_content = template.render(context)

            # Generate PDF
            pdf_file = HTML(
                string=html_content,
                base_url=request.build_absolute_uri()
            ).write_pdf()

            # Prepare response
            response = HttpResponse(pdf_file, content_type="application/pdf")

            # Generate filename with customer data indicator
            data_suffix = "_with_customer" if show_customer_data else "_no_customer"
            filename = f"order_{order.id}{data_suffix}.pdf"

            response["Content-Disposition"] = f'inline; filename="{filename}"'
            response["Content-Length"] = len(pdf_file)
            response["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response["Pragma"] = "no-cache"
            response["Expires"] = "0"

            return response

        except Order.DoesNotExist:
            return HttpResponse("Order not found", status=404)

        except Exception as e:
            return HttpResponse("Error generating PDF", status=500)

    @staticmethod
    def get_order_summary(order):
        """
        Calculate order summary including totals and discounts.

        Args:
            order (Order): The order instance

        Returns:
            dict: Dictionary containing price calculations
        """
        try:
            summary = {
                'subtotal': order.order_price or Decimal('0.00'),
                'promocode_discount': order.promocode_discount or Decimal('0.00'),
                'total_price': order.total_price or Decimal('0.00'),
                'promo_code_value': None,
            }

            if order.promo_code_fk:
                summary['promo_code_value'] = getattr(order.promo_code_fk, 'discount_amount', None)

            return summary

        except Exception as e:
            return {
                'subtotal': Decimal('0.00'),
                'promocode_discount': Decimal('0.00'),
                'total_price': Decimal('0.00'),
                'promo_code_value': None,
            }