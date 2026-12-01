# T0 轻量档示例

纯文档变更走 T0：只跑 `G-META-01`、`G-TIER-01`、`G-SPEC-L1`、`G-COST-01`、`G-COST-02`，预算 60s。

不适用：BDD/TDD/DDD/TRACE/ORACLE/MUT/REVIEW 在该分级下为 `skip`，不计入通过率。

判断标准：diff 能用一句话说清、无行为变更、无受保护信号。详见 `docs/GATE-POLICY.md`。
