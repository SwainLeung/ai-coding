# Security and data boundary

- 本仓库不含凭据、token、真实客户数据或生产日志。示例优惠券参数为演示值，不对应任何生产规则。
- `config/binding.local.json` 只含本机路径，已被 `.gitignore` 忽略；公开基线只保留 `binding.example.json`。
- 治理/控制面仓库只读；`scripts/register_project.py --write` 只写 `D:\AI Agent Governance\config\project-roots.local.json`，且写前自动备份。
- `examples/*/oracle/` 与 `config/truth-oracle.json` 为受保护真值，实现侧与 Agent 不得写入；哈希漂移由 `G-ORACLE-01` 判失败。
- `.agent-manager/`、`reports/local/` 等运行态目录不入库。
- Excel 与账本不含个人信息；如需接入真实业务数据，先在 `CHANGELOG.md` 记录来源与脱敏方式。
