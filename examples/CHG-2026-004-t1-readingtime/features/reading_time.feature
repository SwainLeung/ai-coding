# language: zh-CN
功能: 文章阅读时长估算

  @req:REQ-001 @test:test_400_words_is_two_minutes
  场景: 按字数估算分钟数
    假如 文章有 400 字且没有代码块
    当 计算阅读时长
    那么 结果为 2 分钟

  @req:REQ-002 @test:test_code_blocks_add_time
  场景: 代码块计入阅读成本
    假如 文章有 200 字和 4 个代码块
    当 计算阅读时长
    那么 结果为 2 分钟
