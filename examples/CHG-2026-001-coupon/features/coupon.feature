# language: zh-CN
功能: 新用户首单满减券

  @req:REQ-001 @test:test_new_user_gets_2000_off
  场景: 新用户首单满 100 元减 20 元
    假如 用户注册了 3 天且没有已支付订单
    当 订单金额为 12000 分
    那么 本次优惠为 2000 分

  @req:REQ-002 @test:test_non_new_user_gets_nothing
  场景: 老用户不享受首单券
    假如 用户已有已支付订单
    当 订单金额为 12000 分
    那么 本次优惠为 0 分

  @req:REQ-003 @test:test_below_threshold_gets_nothing
  场景: 未达门槛不发券
    假如 用户是新用户
    当 订单金额为 9999 分
    那么 本次优惠为 0 分

  @req:REQ-004 @test:test_cap_per_user_is_enforced
  场景: 累计优惠接近上限时只补差额
    假如 用户是新用户
    并且 用户已用优惠 4500 分
    当 订单金额为 12000 分
    那么 本次优惠为 500 分
