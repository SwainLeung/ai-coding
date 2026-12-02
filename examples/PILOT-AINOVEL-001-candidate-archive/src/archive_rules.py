# -*- coding: utf-8 -*-
"""候选稿版本归档规则（影子实现，用于门禁验证；不是 AI novel 目标仓库代码副本）。"""

VALID_KINDS = ("baseline", "manual")


def _validate_chapter(chapter):
    if not isinstance(chapter, int) or chapter < 1:
        raise ValueError("chapter must be a positive integer")


def next_version_number(versions, chapter):
    """同一章节的下一个版本号；空章节从 1 开始。"""
    _validate_chapter(chapter)
    nums = [v["version"] for v in versions if v.get("chapter") == chapter]
    return max(nums) + 1 if nums else 1


def select_restore_target(versions, chapter, version):
    """返回可恢复的手工版本；baseline 不可恢复。"""
    _validate_chapter(chapter)
    for candidate in versions:
        if candidate.get("chapter") == chapter and candidate.get("version") == version:
            if candidate.get("kind") != "manual":
                raise PermissionError("only manual versions can be restored")
            return candidate
    raise KeyError(f"version {version} not found for chapter {chapter}")


def compare_versions(base, target):
    """按章节比较两个版本列表，返回排序后的 added/removed/changed。"""
    base_index = {item["chapter"]: item for item in base}
    target_index = {item["chapter"]: item for item in target}
    added = sorted(set(target_index) - set(base_index))
    removed = sorted(set(base_index) - set(target_index))
    changed = sorted(
        chapter
        for chapter in set(base_index) & set(target_index)
        if base_index[chapter].get("sha256") != target_index[chapter].get("sha256")
    )
    return {"added": added, "removed": removed, "changed": changed}
