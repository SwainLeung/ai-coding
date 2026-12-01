# -*- coding: utf-8 -*-
"""CHG-2026-001 的 TDD 测试。每个测试对应 spec.json 的一条验收标准。"""

import unittest
from datetime import datetime

from coupon_clock import days_between
from coupon_rules import is_new_user, quote_coupon


class CouponQuoteTests(unittest.TestCase):
    def test_new_user_gets_2000_off(self):
        self.assertEqual(quote_coupon(12000, 3, False, 0), 2000)

    def test_non_new_user_gets_nothing(self):
        self.assertEqual(quote_coupon(12000, 30, True, 0), 0)

    def test_below_threshold_gets_nothing(self):
        self.assertEqual(quote_coupon(9999, 3, False, 0), 0)

    def test_day_seven_is_new_user(self):
        self.assertTrue(is_new_user(7, False))
        self.assertEqual(quote_coupon(10000, 7, False, 0), 2000)

    def test_day_eight_is_not_new_user(self):
        self.assertFalse(is_new_user(8, False))
        self.assertEqual(quote_coupon(12000, 8, False, 0), 0)

    def test_cap_per_user_is_enforced(self):
        self.assertEqual(quote_coupon(12000, 3, False, 4500), 500)
        self.assertEqual(quote_coupon(12000, 3, False, 5000), 0)

    def test_paid_user_within_window_gets_nothing(self):
        """注册 7 天内但已有支付订单：不是新用户（杀死 MUT-06）。"""
        self.assertFalse(is_new_user(3, True))
        self.assertEqual(quote_coupon(12000, 3, True, 0), 0)

    def test_days_between_whole_days(self):
        now = datetime(2026, 12, 1, 12, 0, 0)
        self.assertEqual(days_between(datetime(2026, 11, 24, 12, 0, 0), now), 7)


if __name__ == "__main__":
    unittest.main()
