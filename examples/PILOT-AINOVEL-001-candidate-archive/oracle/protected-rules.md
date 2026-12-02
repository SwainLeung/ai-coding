# 受保护规则 · 候选稿版本归档（影子试点）

以下规则来自 `AI novel` 候选稿归档需求，Agent 可读、可在测试中断言，但不得修改本目录。

1. 恢复目标只能是 `kind=manual`；`baseline` 一律拒绝并抛 `PermissionError`。
2. 同一章节的版本号 = 当前最大值 + 1；空章节从 1 开始，不得复用。
3. `compare_versions` 的 `added`/`removed`/`changed` 必须按章节升序，不得互换。
4. `changed` 的判定是哈希不同，不是哈希相同。
5. 章节号必须是 >= 1 的整数；0、负数、字符串均抛 `ValueError`。
6. 规则变更必须先改本目录并重新签核，再改实现与测试；顺序不可倒置。

违反以上任一条，`G-ORACLE-01` 或 `G-MUT-01` 必须失败。
