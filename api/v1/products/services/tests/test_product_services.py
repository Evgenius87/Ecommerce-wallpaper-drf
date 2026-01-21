"""
Tests for product_services.py module.

This module contains tests for the utility functions in the product_services module,
specifically focusing on the generate_sku function.
"""

import unittest
from api.v1.products.services.product_services import generate_sku


class TestGenerateSku(unittest.TestCase):
    """Tests for the generate_sku function."""

    def test_basic_sku_generation(self):
        """Test basic SKU generation with valid product and category IDs."""
        # Test case: product_id=123, category_id=45 should result in '45123'
        self.assertEqual(generate_sku(123, 45), '4500123')

        # Test case: product_id=1, category_id=2 should result in '00021'
        self.assertEqual(generate_sku(1, 2), '2000001')

        # Test case: product_id=9999, category_id=99 should result in '99999'
        self.assertEqual(generate_sku(9999, 99), '9909999')

    def test_none_category(self):
        """Test SKU generation when category_id is None."""
        # Test case: product_id=123, category_id=None should result in '00123'
        self.assertEqual(generate_sku(123, None), '0000123')

        # Test case: product_id=9, category_id=None should result in '00009'
        self.assertEqual(generate_sku(9, None), '0000009')

    def test_long_sku_truncation(self):
        """Test SKU generation when the resulting SKU would be longer than 5 characters."""
        # Test case: product_id=123456, category_id=78 should result in '23456'
        self.assertEqual(generate_sku(123456, 78), '8123456')

        # Test case: product_id=9876, category_id=543 should result in '43987'
        self.assertEqual(generate_sku(9876, 543), '5439876')

    def test_zero_values(self):
        """Test SKU generation with zero values."""
        # Test case: product_id=0, category_id=0 should result in '00000'
        self.assertEqual(generate_sku(0, 0), '0000000')

        # Test case: product_id=0, category_id=None should result in '00000'
        self.assertEqual(generate_sku(0, None), '0000000')

    def test_padding(self):
        """Test SKU padding when the combined length is less than 5."""
        # Test case: product_id=1, category_id=1 should result in '00011'
        self.assertEqual(generate_sku(1, 1), '1000001')

        # Test case: product_id=12, category_id=3 should result in '00312'
        self.assertEqual(generate_sku(12, 3), '3000012')


if __name__ == '__main__':
    unittest.main()