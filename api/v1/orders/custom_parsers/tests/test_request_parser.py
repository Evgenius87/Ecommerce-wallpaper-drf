import json
import io

from django.test import tag
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase
from PIL import Image

from api.v1.products.factories.product_factories import ProductFactory
from api.v1.textures.factories.textures_factory import TextureFactory


EXCLUDED_KEYS = ["crop_image", "custom_image"]


class CustomMultipartParserTests(APITestCase):
    def setUp(self):
        self.texture = TextureFactory()
        self.product = ProductFactory()
        self.delivery_data = {
            "delivery_city_np": "Kyiv",
            "delivery_department_np": "123",
        }
        self.order_item_data = {
            "width": "50",
            "height": "30",
            "area": "1500",
            "texture_fk": self.texture.id,
            "service_city": "Kyiv",
            "price": "1000.00",
            "product_fk": self.product.id,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True,
            },
            "crop_image": SimpleUploadedFile(
                "crop_image.jpg", self.generate_image_content(), content_type="image/jpeg"
            ),
        }

    def generate_image_content(self):
        image = Image.new("RGB", (10, 10), color="red")
        byte_io = io.BytesIO()
        image.save(byte_io, format="JPEG")
        byte_io.seek(0)
        return byte_io.read()

    def prepare_request_data(self, override_data=None):
        data = {
            "metadata": json.dumps({"first_name": "John", "last_name": "Doe"}),
            "delivery_fk": json.dumps(self.delivery_data),
            "order_items": json.dumps([
                {
                    key: value
                    for key, value in self.order_item_data.items()
                    if key not in EXCLUDED_KEYS
                }
            ]),
            "payment_type": "full",
        }

        if override_data:
            for key, value in override_data.items():
                if value is None:
                    data.pop(key, None)
                else:
                    data[key] = value

        files = {
            "order_items[0][crop_image]": self.order_item_data["crop_image"],
        }
        return {**data, **files}

    @tag("orders", "parser")
    def test_parse_valid_data(self):
        data = self.prepare_request_data()
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("metadata", response.data)
        self.assertIn("order_items", response.data)

    @tag("orders", "parser")
    def test_parse_empty_order_items(self):
        override_data = {"order_items": json.dumps([])}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["order_items"], [])

    @tag("orders", "parser")
    def test_parse_invalid_json(self):
        override_data = {"order_items": "invalid_json"}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertEqual(response.data["detail"], "JSON parse error: Expecting value: line 1 column 1 (char 0)")

    @tag("orders", "parser")
    def test_parse_missing_files(self):
        override_data = {
            "order_items": json.dumps([
                {key: value for key, value in self.order_item_data.items() if key not in EXCLUDED_KEYS}
            ])
        }
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    @tag("orders", "parser")
    def test_parse_missing_order_items_key(self):
        override_data = {"order_items": ""}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("metadata", response.data)
        self.assertEqual(response.data["order_items"], [])

    @tag("orders", "parser")
    def test_parse_missing_metadata_and_delivery_fk(self):
        override_data = {}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("delivery_fk", response.data)
        self.assertIn("metadata", response.data)

    @tag("orders", "parser")
    def test_parse_invalid_order_items_json(self):
        override_data = {"order_items": "invalid_json"}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertEqual(response.data["detail"], "JSON parse error: Expecting value: line 1 column 1 (char 0)")

    @tag("orders", "parser")
    def test_parse_no_order_items_key(self):
        override_data = {"order_items": ""}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("order_items", response.data)
        self.assertTrue(isinstance(response.data["order_items"], list))

    @tag("orders", "parser")
    def test_parse_no_metadata(self):
        override_data = {"metadata": None}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("metadata", response.data)

    @tag("orders", "parser")
    def test_parse_no_delivery_fk(self):
        override_data = {"delivery_fk": None}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("delivery_fk", response.data)

    @tag("orders", "parser")
    def test_parse_partial_order_items(self):
        override_data = {
            "order_items": json.dumps([
                {"width": "50", "price": "1000.00", "promo_code": "qwert"}
            ])
        }
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("order_items", response.data)

    @tag("orders", "parser")
    def test_parse_empty_order_items_list(self):
        override_data = {"order_items": json.dumps([])}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["order_items"], [])


    @tag("orders", "parser")
    def test_parse_invalid_json_in_metadata(self):
        override_data = {"metadata": "invalid_json"}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertEqual(response.data["detail"], "JSON parse error: Expecting value: line 1 column 1 (char 0)")

    @tag("orders", "parser")
    def test_parse_invalid_order_items_structure(self):
        override_data = {"order_items": json.dumps("invalid_structure")}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertIn("Invalid structure in 'order_items'", response.data["detail"])

    @tag("orders", "parser")
    def test_order_items_invalid_json_format(self):
        override_data = {"order_items": "not_json"}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertIn("JSON parse error", response.data["detail"])

    @tag("orders", "parser")
    def test_order_items_with_non_dict_element(self):
        override_data = {"order_items": json.dumps([["not", "a", "dict"]])}
        data = self.prepare_request_data(override_data)
        response = self.client.post("/api/v1/orders/order/", data=data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertIn("Invalid structure in 'order_items'", response.data["detail"])





