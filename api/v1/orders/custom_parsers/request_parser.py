import json

from rest_framework.parsers import MultiPartParser, ParseError


class CustomMultipartParser(MultiPartParser):
    def parse(self, stream, media_type=None, parser_context=None):
        parsed_data = super().parse(stream, media_type, parser_context)
        data = parsed_data.data.dict()
        files = parsed_data.files

        try:
            for key in ["metadata", "delivery_fk"]:
                if key in data:
                    data[key] = json.loads(data[key])
            order_items = json.loads(data.get("order_items", "[]") or "[]")
            if not isinstance(order_items, list):
                raise ParseError("Invalid structure in 'order_items': expected a list.")

            for idx, item in enumerate(order_items):
                if not isinstance(item, dict):
                    raise ParseError(f"Invalid structure in 'order_items' at index {idx}: expected a dictionary.")
                for file_key in ["crop_image", "custom_image"]:
                    file_field = f"order_items[{idx}][{file_key}]"
                    if file_field in files:
                        item[file_key] = files[file_field]
                    else:
                        item[file_key] = None

            data["order_items"] = order_items

        except json.JSONDecodeError as e:
            raise ParseError(f"JSON parse error: {str(e)}")

        data.update(files.dict())
        return data


