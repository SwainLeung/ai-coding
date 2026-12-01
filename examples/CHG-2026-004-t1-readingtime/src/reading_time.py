# -*- coding: utf-8 -*-
"""文章阅读时长估算（T1 示例实现）。"""

WORDS_PER_MINUTE = 200
CODE_BLOCK_SECONDS = 15


def estimate_minutes(words, code_blocks=0):
    """返回整数分钟，最少 1 分钟；负数输入抛 ValueError。"""
    if words < 0 or code_blocks < 0:
        raise ValueError("words and code_blocks must be non-negative")
    seconds = words / WORDS_PER_MINUTE * 60 + code_blocks * CODE_BLOCK_SECONDS
    return max(1, round(seconds / 60))
