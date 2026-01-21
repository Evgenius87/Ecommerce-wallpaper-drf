import io
import json
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import tag, override_settings
from PIL import Image
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.reverse import reverse
from unittest.mock import MagicMock, patch

from api.v1.orders.factories import DeliveryFactory
from api.v1.orders.models.models import Order
from api.v1.orders.models.models import OrderItem
from api.v1.products.factories.product_factories import ProductFactory
from api.v1.products.models.models import Categories
from api.v1.products.models.models import FavoriteProducts
from api.v1.products.models.models import Products
from api.v1.textures.factories.textures_factory import TextureFactory
from api.v1.orders.factories.order_factories import OrderFactory, UserFactory, OrderItemFactory
from api.v1.textures.models.models import Textures


class OrderViewTestCase(APITestCase):
    def setUp(self):
        self.texture = TextureFactory(name="Test Texture")
        self.product = ProductFactory(name="Test Product")
        self.delivery_data = {
            "delivery_city_np": "Kyiv",
            "delivery_department_np": "123"
        }
        self.order_item_data = {
            "width": "50",
            "height": "30",
            "area": "1500",
            "crop_image": SimpleUploadedFile("crop_image.jpg", self.generate_image_content(), content_type="image/jpeg"),
            "custom_image": SimpleUploadedFile("custom_image.jpg", self.generate_image_content(), content_type="image/jpeg"),
            "texture_fk": self.texture.id,
            "service_city": "Kyiv",
            "price": "1000.00",
            "product_fk": self.product.id,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True
            }
        }
        self.order_data = {
            "metadata": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+380123456789"
            },
            "delivery_fk": self.delivery_data,
            "payment_type": "full",
            "comment": "Please deliver after 6 PM.",
            "order_items": [self.order_item_data]
        }

    def generate_image_content(self):
        image = Image.new("RGB", (10, 10), color="red")
        byte_io = io.BytesIO()
        image.save(byte_io, format="JPEG")
        byte_io.seek(0)
        return byte_io.read()

    def prepare_request_data(self, override_data=None):
        data = {
            "metadata": json.dumps(self.order_data["metadata"]),
            "delivery_fk": json.dumps(self.delivery_data),
            "payment_type": self.order_data["payment_type"],
            "comment": self.order_data["comment"],
            "order_items": json.dumps([
                {
                    "width": self.order_item_data["width"],
                    "height": self.order_item_data["height"],
                    "area": self.order_item_data["area"],
                    "texture_fk": self.order_item_data["texture_fk"],
                    "service_city": self.order_item_data["service_city"],
                    "price": self.order_item_data["price"],
                    "product_fk": self.order_item_data["product_fk"],
                    "custom_color": self.order_item_data["custom_color"],
                    "quantity": self.order_item_data["quantity"],
                    "additional": self.order_item_data["additional"],
                }
            ])
        }

        if override_data:
            data.update(override_data)
        files = {
            "order_items[0][crop_image]": self.order_item_data["crop_image"],
            "order_items[0][custom_image]": self.order_item_data["custom_image"],
        }
        return {**data, **files}

    # @tag("orders", "views")
    # def test_create_order_success(self):
    #     data = self.prepare_request_data()
    #
    #     response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
    #     self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    #     self.assertIn("metadata", response.data)
    #     self.assertIn("order_items", response.data)


    @tag("orders", "views")
    def test_create_order_invalid_data(self):
        override_data = {
            "order_items": json.dumps([
                {
                    "width": self.order_item_data["width"],
                    "height": self.order_item_data["height"],
                    "area": self.order_item_data["area"],
                    "texture_fk": self.order_item_data["texture_fk"],
                    "service_city": self.order_item_data["service_city"],
                    "price": -1000.00,
                    "product_fk": self.order_item_data["product_fk"],
                    "custom_color": self.order_item_data["custom_color"],
                    "quantity": self.order_item_data["quantity"],
                    "additional": self.order_item_data["additional"],
                }
            ])
        }
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("order_items", response.data)
        self.assertIn("price", response.data["order_items"][0])
        self.assertEqual(response.data["order_items"][0]["price"][0], "Price must be greater than zero.")

    @tag("orders", "views")
    def test_create_order_partial_data(self):
        override_data = {
            "metadata": json.dumps({"first_name": "John", "last_name": "Doe"}),
            "delivery_fk": json.dumps({"delivery_city_np": "Kyiv"}),
            "order_items": json.dumps([
                {
                    "width": self.order_item_data["width"],
                    "price": self.order_item_data["price"],
                    "product_fk": self.order_item_data["product_fk"],
                }
            ])
        }
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def tearDown(self):
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()
        Textures.objects.all().delete()
        Order.objects.all().delete()


class OrderCheckViewTests(APITestCase):
    def setUp(self):
        self.user = UserFactory()
        self.client.force_authenticate(user=self.user)
        self.regular_order = OrderFactory(user_fk=self.user, is_quick_order=False)
        self.quick_order = OrderFactory(user_fk=self.user, is_quick_order=True)
        self.other_user = UserFactory()
        self.other_order = OrderFactory(user_fk=self.other_user)

    @tag("orders", "views")
    def test_authenticated_user_regular_order(self):
        url = f"/api/v1/orders/{self.regular_order.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @tag("orders", "views")
    def test_unauthorized_user(self):
        self.client.force_authenticate(user=None)  # Забороняємо авторизацію
        url = f"/api/v1/orders/{self.regular_order.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @tag("orders", "views")
    def test_order_not_found(self):
        non_existent_order_id = self.regular_order.id + 999  # ID, який точно не існує
        url = f"/api/v1/orders/{non_existent_order_id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["detail"], "No Order matches the given query.")

    @tag("orders", "views")
    def test_authenticated_user_quick_order(self):
        url = f"/api/v1/orders/{self.quick_order.id}/"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("metadata", response.data)
        self.assertIn("created_at", response.data)
        self.assertIn("order_items", response.data)
        self.assertEqual(response.data["order_items"], [])

    def tearDown(self):
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()
        Textures.objects.all().delete()
        Order.objects.all().delete()


class OrdersViewTests(APITestCase):
    def setUp(self):
        self.user = UserFactory()
        self.client.force_authenticate(user=self.user)
        self.order = OrderFactory()
        self.url = "/api/v1/orders/"

    @tag("orders", "views")
    def test_unauthorized_user_orders_list(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("detail", response.data)

    @tag("orders", "views")
    def test_empty_orders_list(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 5)

    def tearDown(self):
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()
        Textures.objects.all().delete()
        Order.objects.all().delete()


@override_settings(
    MEDIA_ROOT=tempfile.mkdtemp(),
    TEMPLATES=[{
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': ['api/v1/orders/templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    }]
)
class CreatePDFViewTestCase(APITestCase):
    """Test cases for CreatePDFView."""

    def setUp(self):
        """Set up test data."""
        self.order = OrderFactory()
        self.order_item = OrderItemFactory(order_fk=self.order)
        self.url = reverse('create_pdf', kwargs={'order_id': self.order.id})



    @patch('api.v1.orders.views.order_views.HTML')
    def test_successful_pdf_generation(self, mock_html):
        """Test successful PDF generation for existing order."""
        import os
        template_dir = 'api/v1/orders/templates/orders'
        os.makedirs(template_dir, exist_ok=True)

        template_content = """
        <html>
        <head>
            <title>Order {{ order.id }}</title>
        </head>
        <body>
            <h1>Order #{{ order.id }}</h1>
            <p>Created: {{ order.created_at }}</p>
            <p>Payment Type: {{ order.payment_type }}</p>
            {% if order.order_items.all %}
                <h2>Order Items:</h2>
                <ul>
                {% for item in order.order_items.all %}
                    <li>{{ item.product_fk.name }} - Quantity: {{ item.quantity }}</li>
                {% endfor %}
                </ul>
            {% endif %}
        </body>
        </html>
        """

        with open(f'{template_dir}/test_order_pdf.html', 'w') as f:
            f.write(template_content)

        # Mock PDF generation
        mock_pdf_content = b'%PDF-1.4 fake pdf content'
        mock_html_instance = MagicMock()
        mock_html_instance.write_pdf.return_value = mock_pdf_content
        mock_html.return_value = mock_html_instance

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertEqual(response['Content-Disposition'], f'inline; filename="order_{self.order.id}_with_customer.pdf"')
        self.assertEqual(response['Content-Length'], str(len(mock_pdf_content)))
        self.assertEqual(response['Cache-Control'], 'no-cache, no-store, must-revalidate')

        # Verify HTML was called for PDF generation
        mock_html.assert_called_once()

        os.remove(f'{template_dir}/test_order_pdf.html')


    def test_order_not_found(self):
        """Test response when order does not exist."""
        non_existent_url = reverse('create_pdf', kwargs={'order_id': 99999})
        response = self.client.get(non_existent_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.content.decode(), "Order not found")


    def test_template_not_found(self):
        """Test response when template file does not exist."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def tearDown(self):
        """Clean up created objects after each test."""
        Order.objects.all().delete()


class QuickOrderViewTest(APITestCase):
    def setUp(self):
        self.product = ProductFactory()
        self.user = UserFactory()
        self.delivery = DeliveryFactory()
        self.valid_data = {
            "metadata": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+380123456789",
            },
            "order_items": [
                {
                    "product_fk": self.product.id,
                }
            ],
            "is_quick_order": True,
            "delivery_fk":None
        }


    @tag("orders", "views")
    def test_quick_order_with_partial_order_items(self):
        invalid_data = {
            "metadata": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+380123456789",
            },
            "order_items": None,
            "is_quick_order": True,
            "delivery_fk": None,
        }
        url = "/api/v1/orders/quickorder/"
        response = self.client.post(url, data=invalid_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)

    def tearDown(self):
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()
        Textures.objects.all().delete()
        Order.objects.all().delete()
