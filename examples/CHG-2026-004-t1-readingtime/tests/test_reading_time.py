# -*- coding: utf-8 -*-
"""CHG-2026-004 的测试。"""

import unittest

from reading_time import estimate_minutes


class ReadingTimeTests(unittest.TestCase):
    def test_400_words_is_two_minutes(self):
        self.assertEqual(estimate_minutes(400), 2)

    def test_200_words_is_one_minute(self):
        self.assertEqual(estimate_minutes(200), 1)

    def test_zero_words_still_one_minute(self):
        self.assertEqual(estimate_minutes(0), 1)

    def test_code_blocks_add_time(self):
        self.assertEqual(estimate_minutes(200, 4), 2)

    def test_negative_words_raises(self):
        with self.assertRaises(ValueError):
            estimate_minutes(-1)

    def test_negative_code_blocks_raises(self):
        with self.assertRaises(ValueError):
            estimate_minutes(100, -1)


if __name__ == "__main__":
    unittest.main()
