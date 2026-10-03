# POP&半托管结算接口升级-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2012
- **Section**: All Announcements
- **docId**: 2012
- **Author**: WB607948
- **Last modified**: 2026-04-21 11:09:48
- **Views**: 8799

---

# 1、业务背景和价值

## 背景

  1. 收支费用项无分类、产生原因模糊、无概览视图
  2. 订单概览数字解释不够清楚
  3. 纠纷退款金额加强展示，且区分售中退和售后退
  4. 各金额概念问题仍有大量咨询。本次优化需要配合图文进一步解释金额含义
  5. 收支流水自动化配置



## 价值

  1. 统一海外托管&POP跨境&半托管商家账房页面，提升商家体验
  2. 商家满意度提升



# 2、项目范围及时间节奏

2.1、**项目范围：** 跨境POP、半托管

订单明细：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_结算1_1768462682602__SNTg.png)

  


收支明细：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_结算2_1768462698324__I34l.png)

2.2、AE卖家工作台上线节奏：

  1. 2025年12月29日上线
  2. 2026年01月29日全量



2.3、ISV灰测逻辑：白名单 ( **ISV伙伴提供商家账号和APPKEY，联系平台技术支持进行统一加白，进行功能测试。**)

2.4、API上线时间（ISV可以正式调用的时间）：

  1. 2026年02月05日 - 白名单开量上线
  2. 2026年03月19日 - 100%开量上线（2026年3月4日变更全量时间）



2.5、ISV不改造对商家的具体影响：

如ISV未在0312上线，针对**资金结算相关接口** 的调用返回会出现无数据、数据不匹配等结果，所产生的一切风险、责任和费用均由ISV伙伴承担，感谢您的理解和配合。

2.6、其他注意事项，如有请补充：

  


# 3、API及改动点

  


  


**名称**| **URL**| **PATH**| **改动点**|  影响范围  
---|---|---|---|---  
资金账房收支流水详情查询| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST)| aliexpress.fund.merchant.recipet.flowdetail.query| 切换数据源| 底层切换数据源：reciptFlowName （收支流水名称）返回value格式改造 ：与新版账房保持一致receiptFlowRemark（收支流水备注）改造 ：与新版账房保持一致receiptFlowType（收支流水类型）收支流水范围改造：补充收支流水类型和商家后台保持一致toIdentityType（入资方）&fromIdentityType（出资方）改造：新增settle_channel结算渠道  
订单明细| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.orderdetail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.orderdetail&methodType=GET/POST)| aliexpress.fund.merchant.orderdetail| 切换数据源| 底层切换数据源：数据源替换（fee_type种类与账房2.0订单明细保持一致）数据粒度变化子单+费用粒度=>子单粒度未结算un_settled_reason枚举值变化 SETTLED 已结算， CHARGEBACK_FREEZE 拒付冻结， REVERSE 纠纷， LOAN_TIME_NOT_ARRIVED 未到放款时间 NOT_SHIPPING 未发货， NOT_ACCEPT_GOODS 未确认收货 NOT_MET_CONDITIONS 未到放款条件新增字段 platformCommissionAmount：平台分账 platformCommissionRefundAmount：平台分账退回  
资金账房收支配置查询| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST)| aliexpress.fund.merchant.recipet.config.query| 切换数据源| 底层切换数据源：code 值变化：与新版账房保持一致name 翻译值变化：与新版账房保持一致  
查询订单放款信息| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findloanlistquery](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findloanlistquery)| aliexpress.trade.redefining.findloanlistquery不再维护| aliexpress.fund.merchant.orderdetail推荐使用| 1、相比原接口order_amount（金额）更准确2、佣金类型在原有货款佣金&联盟佣金上新增：交易服务费、营销技术服务费、cashback、金币营销费、营销智投服务费、新商孵化费等。后续新增都会体现汇总在平台分账&平台分账退回字段

---

## 中文原文

# 1、业务背景和价值

## 背景

  1. 收支费用项无分类、产生原因模糊、无概览视图
  2. 订单概览数字解释不够清楚
  3. 纠纷退款金额加强展示，且区分售中退和售后退
  4. 各金额概念问题仍有大量咨询。本次优化需要配合图文进一步解释金额含义
  5. 收支流水自动化配置



## 价值

  1. 统一海外托管&POP跨境&半托管商家账房页面，提升商家体验
  2. 商家满意度提升



# 2、项目范围及时间节奏

2.1、**项目范围：** 跨境POP、半托管

订单明细：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_结算1_1768462682602__SNTg.png)

  


收支明细：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_结算2_1768462698324__I34l.png)

2.2、AE卖家工作台上线节奏：

  1. 2025年12月29日上线
  2. 2026年01月29日全量



2.3、ISV灰测逻辑：白名单 ( **ISV伙伴提供商家账号和APPKEY，联系平台技术支持进行统一加白，进行功能测试。**)

2.4、API上线时间（ISV可以正式调用的时间）：

  1. 2026年02月05日 - 白名单开量上线
  2. 2026年03月26日 - 100%开量上线（2026年3月17日变更全量时间）



2.5、ISV不改造对商家的具体影响：

如ISV未在0312上线，针对**资金结算相关接口** 的调用返回会出现无数据、数据不匹配等结果，所产生的一切风险、责任和费用均由ISV伙伴承担，感谢您的理解和配合。

2.6、其他注意事项，如有请补充：

  


# 3、API及改动点

  


  


**名称**| **URL**| **PATH**| **改动点**|  影响范围  
---|---|---|---|---  
资金账房收支流水详情查询| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST)| aliexpress.fund.merchant.recipet.flowdetail.query| 切换数据源| 底层切换数据源：reciptFlowName （收支流水名称）返回value格式改造 ：与新版账房保持一致receiptFlowRemark（收支流水备注）改造 ：与新版账房保持一致receiptFlowType（收支流水类型）收支流水范围改造：补充收支流水类型和商家后台保持一致toIdentityType（入资方）&fromIdentityType（出资方）改造：新增settle_channel结算渠道  
订单明细| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.orderdetail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.orderdetail&methodType=GET/POST)| aliexpress.fund.merchant.orderdetail| 切换数据源| 底层切换数据源：数据源替换（fee_type种类与账房2.0订单明细保持一致）数据粒度变化子单+费用粒度=>子单粒度未结算un_settled_reason枚举值变化 SETTLED 已结算， CHARGEBACK_FREEZE 拒付冻结， REVERSE 纠纷， LOAN_TIME_NOT_ARRIVED 未到放款时间 NOT_SHIPPING 未发货， NOT_ACCEPT_GOODS 未确认收货 NOT_MET_CONDITIONS 未到放款条件新增字段 platformCommissionAmount：平台分账 platformCommissionRefundAmount：平台分账退回  
资金账房收支配置查询| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST)| aliexpress.fund.merchant.recipet.config.query| 切换数据源| 底层切换数据源：code 值变化：与新版账房保持一致name 翻译值变化：与新版账房保持一致  
查询订单放款信息| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findloanlistquery](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findloanlistquery)| aliexpress.trade.redefining.findloanlistquery不再维护| aliexpress.fund.merchant.orderdetail推荐使用| 1、相比原接口order_amount（金额）更准确2、佣金类型在原有货款佣金&联盟佣金上新增：交易服务费、营销技术服务费、cashback、金币营销费、营销智投服务费、新商孵化费等。后续新增都会体现汇总在平台分账&平台分账退回字段
