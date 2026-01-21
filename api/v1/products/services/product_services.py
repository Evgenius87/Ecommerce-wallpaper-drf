"""Utility functions for the Products module in the ArtDealer project.

This module provides utility functions to support product-related operations, such as 
generating unique stock-keeping unit (SKU) codes for products.

Functions:
    - generate_sku: Generates a random SKU consisting of letters.

Example Usage:
    sku = generate_sku()
    print(sku)  # Output: 'A1B2C'

"""


def generate_sku(product_id: int, category_id: int | None) -> str:
    """
        Generates a unique Stock Keeping Unit (SKU) for a product based on its ID and category.

        The function creates an SKU by combining the category ID and product ID.
        If no category is provided (None), a value of "0000" is used.
        The result is limited to 5 characters, truncating from the left if the length exceeds 5.
        If the length is less than 5 characters, zeros are added as padding.

        Args:
            product_id (int): The product identifier.
            category_id (int | None): The category identifier for the product or None if no category is specified.

        Returns:
            str: The formatted SKU with a length of 5 characters.

        Examples:
            >>> generate_sku(123, 45)
            '4500123'
            >>> generate_sku(123, None)
            '0000123'
            >>> generate_sku(123456, 78)
            '8123456'
        """

    prod_id = str(product_id)
    cat_id = str(category_id)

    if not category_id:
        cat_id = "000000"

    sku = cat_id + prod_id
    if len(sku) > 7:
        return sku[-7:]

    return cat_id + ("0" * (7 - len(sku))) + prod_id
