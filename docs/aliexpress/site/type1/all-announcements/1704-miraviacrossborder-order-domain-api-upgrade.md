# [MiraviaCrossBorder] Order Domain API Upgrade

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1704
- **Section**: All Announcements
- **docId**: 1704
- **Author**: WB01692671
- **Last modified**: 2024-09-20 15:09:58
- **Views**: 4485

---

This announcement is only applicable to Chinese develoers，Chinese developers please switch to Chinese to view，overseas developers please ignore this announcement.

---

## 中文原文

### 一、业务背景

为了优化商家获取订单履约类型的体验，现对订单域部分接口透出信息进行了调整，各位ISV伙伴可以根据实际业务需求进行调整。

  


### 二、具体改动接口

API| 接口地址| 接口文档  
---|---|---  
Miravia订单列表查询| arise.order.list.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.2694ee0cGqDS5U#/api?cid=21394&path=arise.order.list.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.2694ee0cGqDS5U#/api?cid=21394&path=arise.order.list.query&methodType=GET/POST)  
Miravia订单详情查询| arise.order.detail.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.2694ee0cGqDS5U#/api?cid=21394&path=arise.order.detail.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.2694ee0cGqDS5U#/api?cid=21394&path=arise.order.detail.query&methodType=GET/POST)  
  
  


### 三、改动点

1、`arise.order.list.query`接口新增请求参数`filter_delivery_type`字段，用于以订单履约方式筛选订单，对应的枚举值分别为FULFILLMENT_BY_MIRAVIA(FBM、仓发订单)、EXPRESS(DBM、特快)、STANDARD(DBM、标准)、SELLER_OWN_FLEET(DBS、卖家自发货)，该字段为非必填；

2、`arise.order.list.query`接口新增请求参数`filter_seller_remark_text`字段，用于以商家订单备注信息筛选订单，支持模糊搜索商家订单备注，该字段为非必填；

3、`arise.order.list.query`接口新增响应参数`order_modify_time`字段，对应订单修改时间，在`result#data#order_infos`一级下；新增`delivery_type`字段，在`result#data#order_infos#order_lines`一级下，对应枚举值和请求参数`filter_delivery_type`字段一致；

4、`arise.order.detail.query`接口新增响应参数`delivery_type`字段，在`result#data#order_lines`一级下，对应枚举值和`arise.order.list.query`接口请求参数`filter_delivery_type`字段一致。

  


### 四、问题咨询通道

关于openApi接入，各位ISV伙伴遇到任何问题，可以在开放平台提交工单进行咨询，问题分类选择"Miravia跨境"。

开放平台：https://open.aliexpress.com/?spm=a2o9m.11193531.0.0.559a4bd6Aufdyp

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_Snipaste_2024-09-20_15-01-31_1726815710674__NRok.png)
