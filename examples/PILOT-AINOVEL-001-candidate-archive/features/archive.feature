# language: zh-CN
功能: 候选稿版本归档边界

  @req:REQ-001 @test:test_next_version_after_three
  场景: 同章节版本号递增
    假如 第 7 章已有版本 1、2、3
    当 计算下一个版本号
    那么 结果为 4

  @req:REQ-002 @test:test_restore_baseline_is_rejected
  场景: 基线版本不可恢复
    假如 第 7 章存在一个 baseline 版本
    当 尝试恢复该版本
    那么 抛出权限错误

  @req:REQ-003 @test:test_compare_added_removed_changed
  场景: 对比两版差异
    假如 基线包含第 1、2 章，目标包含第 2、3 章且第 2 章哈希变化
    当 对比两版
    那么 added 为 [3]、removed 为 [1]、changed 为 [2]
