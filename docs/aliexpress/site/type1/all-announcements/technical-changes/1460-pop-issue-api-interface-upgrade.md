# pop-Issue API Interface Upgrade

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1460
- **Section**: All Announcements / Technical Changes
- **docId**: 1460
- **Author**: WB01077531
- **Last modified**: 2023-11-23 14:19:44
- **Views**: 5338

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

各位开发者，以下内容为纠纷域API接口升级技术指引文档，所有优化已于11月1日发布上线开放平台。

  


## 背景

根据前期开发者的反馈，平台针对重点API的出入参进行了优化，助力商家在ERP侧纠纷处理提效，商家使用体验提升，以下为详细优化点：

  


## 具体改动接口

API : 纠纷信息查询

接口地址：aliexpress.issue.detail.get

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20898&path=aliexpress.issue.detail.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20898&path=aliexpress.issue.detail.get&methodType=GET/POST)

  


### 改动点：

1、新增返回reverse_detail_status：'reverse_detail_status'，在‘result_object’层级下，表示当前纠纷的详细状态，具体参考备注

2、新增返回product_id：'product_id'，在‘result_object’层级下，表示商品id

3、优化透出商品信息：'product_name'为商品名称, 'product_price'为商品价格,'product_price_currency'为商品币种

4、优化透出需要商家处理的超时任务：'timeout_type' 为超时任务类型；'timeout_trigger_time'为超时时间，具体格式和含义参考备注

5、优化平台方案透出：'platform_solution_list'为平台方案，仅透出CCO最终判决后产生的平台方案
