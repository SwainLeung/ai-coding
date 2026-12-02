# -*- coding: utf-8 -*-
"""PILOT-AINOVEL-001 的 TDD 测试。"""

import unittest

from archive_rules import compare_versions, next_version_number, select_restore_target


def version(chapter, number, kind="manual", sha="a" * 64):
    return {"chapter": chapter, "version": number, "kind": kind, "sha256": sha}


class NextVersionTests(unittest.TestCase):
    def test_next_version_on_empty_chapter(self):
        self.assertEqual(next_version_number([], 7), 1)

    def test_next_version_after_three(self):
        versions = [version(7, 1), version(7, 2), version(7, 3)]
        self.assertEqual(next_version_number(versions, 7), 4)

    def test_other_chapters_do_not_affect_numbering(self):
        versions = [version(7, 1), version(8, 9)]
        self.assertEqual(next_version_number(versions, 7), 2)

    def test_invalid_chapter_raises(self):
        with self.assertRaises(ValueError):
            next_version_number([], 0)


class RestoreTests(unittest.TestCase):
    def test_restore_manual_version_succeeds(self):
        target = version(7, 2, kind="manual")
        self.assertIs(select_restore_target([target], 7, 2), target)

    def test_restore_baseline_is_rejected(self):
        with self.assertRaises(PermissionError):
            select_restore_target([version(7, 1, kind="baseline")], 7, 1)

    def test_restore_missing_version_raises(self):
        with self.assertRaises(KeyError):
            select_restore_target([version(7, 1)], 7, 99)


class CompareTests(unittest.TestCase):
    def test_compare_added_removed_changed(self):
        base = [version(1, 1, sha="a" * 64), version(2, 1, sha="b" * 64)]
        target = [version(2, 1, sha="c" * 64), version(3, 1, sha="d" * 64)]
        self.assertEqual(
            compare_versions(base, target),
            {"added": [3], "removed": [1], "changed": [2]},
        )

    def test_compare_identical_returns_empty(self):
        base = [version(1, 1)]
        self.assertEqual(compare_versions(base, list(base)), {"added": [], "removed": [], "changed": []})


if __name__ == "__main__":
    unittest.main()
