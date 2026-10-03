# POP-发货考核时效API标识上线

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1648
- **Section**: All Announcements
- **docId**: 1648
- **Author**: WB855413
- **Last modified**: 2024-07-16 10:10:08
- **Views**: 6899

---

**POP-发货考核时效API标识上线**

---

## 中文原文

## 一、业务背景

  


为了进一步提升海外买家购物体验，POP订单时效管控逐步从统一时效管控优化为订单个性化规则管控，由于关系到商家超时罚扣，需要ISV伙伴在ERP系统中帮助商家区分每个订单的应发时效，提升商家发货效率&避免被平台处罚。

平台考核规则可参考下方文档

  


  


## 二、POP订单发货规则及API方案

  


### 1、平台规则内容

全球速卖通发货管理规范：<https://rule.aliexpress.com/rule-channels/36963666/124459802#DZk5t>

  


### 2、POP订单API标识

管控颗粒度： 主订单

打标颗粒度：子订单

接口：新版交易订单详情aliexpress.trade.new.redefining.findorderbyid

字段名称：child_order_list --> extend_map 里新增 rs 字段。

  


rs为json格式。其中需关注字段说明：

$.s_c_d.timeoutType ：上网考核时效（48 ｜ 72 | 96）

$.s_c_d.qualifiedTime ：上网考核截止时间（时间戳）

  


时效标签逻辑：每个子单都会给出应发时效，若给商家展示主订单时效，与官方后台一致，展示子单中的最长时效即可。

##
