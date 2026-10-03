# PPU Seller Converting

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1578
- **Section**: All Announcements / Technical Changes
- **docId**: 1578
- **Author**: WB01692671
- **Last modified**: 2024-03-04 13:56:46
- **Views**: 5625

---

This announcement is only applicable to Chinese develoers，Chinese developers please switch to Chinese to view，overseas developers please ignore this announcement.

---

## 中文原文

## 一、背景

西班牙本地消费者协会指出电商平台需要提供售卖的商品计量单位信息给到消费者，以提升消费者体验，但miravia平台目前还未提供该类信息给到消费者。为了提升消费者体验并满足合规的要求，我们提供了miravia添加相关属性相的api，请ISV伙伴们按照流程接入。

部分类目增加sku级别的普通属性：unit_count、unit_count_type，api功能及字段更新预计**2024年3月5日** 上线，预计从**2024年3月13日后** 调整为必填项。**请将您预计改造完成的时间通过钉群反馈给我们，有风险请及时反馈，感谢。**

  


##  二、API列表

[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21392&path=arise.category.attributes.list&methodType=GET](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21392&path=arise.category.attributes.list&methodType=GET)

####   


#### 2.1、Miravia类目API

API路径| 说明| API权限组| 对应渠道  
---|---|---|---  
[arise.category.tree.list](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21392&path=arise.category.tree.list&methodType=GET)| 获取商家有权限发布的渠道类目树信息| Miravia-类目管理| Miravia-类目  
[arise.category.attributes.list](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21392&path=arise.category.attributes.list&methodType=GET)| 获取渠道类目下的属性列表| Miravia-类目管理| Miravia-类目  
  
####   


#### 2.2、Miravia商品API

API路径| 说明| API权限组| API类目  
---|---|---|---  
[arise.product.create](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21390&path=arise.product.create&methodType=POST)| 渠道商品发布| Miravia-商品管理| MIRAVIA-商品  
[arise.product.update](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21390&path=arise.product.update&methodType=POST)| 渠道商品编辑| Miravia-商品管理| MIRAVIA-商品  
[arise.product.query](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21390&path=arise.product.query&methodType=GET)| 渠道商品查询| Miravia-商品管理| MIRAVIA-商品  
  
##   


## 三、Miravia属性查询与发品流程

  


#### 3.1、属性查询

  1. ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/96156500/1708929596026-789b66bf-281b-4145-9f82-8799fe7b157c.jpeg)
  2. api：arise.category.attributes.list



通过这个接口，可以查询商家选择的类目是否有unit_count、unit_count_type；新增入参：is_sku_desc_attr，默认值为false；

判断获取类目下是否有unit_count、unit_count_type逻辑：

将入参is_sku_desc_attr设置为true时，会返回对应类目下的unit_count、unit_count_type，如果接口有返回，则说明该类目下，这两个属性需要回显，由商家填写。

需要填写unit_count、unit_count_type的类目属性出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{ "arise_category_attributes_list_response": {

"attribute_list": {

"attribute": [ {

"is_brand_property": false,

"is_sale_prop": false,

"values": {

"value": [ {

"name": "清洗",

"id": 2002091255} ] },

"customized_pic": false,

"name": "单位计数类型",

"is_key_attribute": false,

"id": 300248001,

"attribute_show_type_value": "3",

"required": true},

{"is_brand_property": false,

"is_sale_prop": false,

"values": {},

"customized_pic": false,

"name": "单位计数",

"is_key_attribute": false,

"id": 200315261,

"attribute_show_type_value": "6",

"required": true } ] },

"success": true,

"request_id": "213bd53317086791032002415"}}

或者

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{"attribute_list": [{

"is_brand_property": false,

"is_sale_prop": false,

"values": [{"name": "Liters",

"id": 2002091088},

{ "name": "Kilograms",

"id": 2002091089},

{ "name": "Units",

"id": 2002091090},

{"name": "Grams",

"id": 2002092086},

{ "name": "Milliliters",

"id": 2002093035

}],

"customized_pic": false,

"name": "unit count type",

"is_key_attribute": false,

"id": 300248001,

"attribute_show_type_value": "3",

"required": false},

{ "is_brand_property": false,

"is_sale_prop": false,

"values": [],

"customized_pic": false,

"name": "Unit Count",

"is_key_attribute": false,

"id": 200315261,

"attribute_show_type_value": "6",

"required": false}],

"success": true,

"request_id": "213bd53317089182148182658"}

单位计数类型：unit_count_type，参数为枚举类型，从arise.category.attributes.list的出参中选择；单位计数：unit_count，参数根据商品实际数据填写。

  


#### 3.2、发布及编辑商品接口

api：arise.product.create、arise.product.update

入参新增字段：unit_count、unit_count_type_value、unit_count_type_text，位于`product#product_sku_list`层级下；

入参示例（截取片段）：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

"product_sku_list": [{

"unit_count": "1", // 新增字段

"unit_count_type_value": 2002091255, // 新增字段

"unit_count_type_text": "Washes", // 新增字段

"sku_discount_price": "22.00",

"sku_stock": 123,

"sku_id": 2068554246770952,

"package_width": "2.00",

"package_height": "2.00",

"sku_property_list": [{

"sku_property_value": "Blue",

"sku_property_name": "Color Family",

"property_value_id": 123085,

"sku_property_id": 226649326} ],

"sku_image_list": ["https://filebroker-es-src.dev-arise.lazada.com/kf/S26cbace3a0544872bafde6ffdf651973K.jpg"],

"sku_price": "23.00",

"package_length": "2.00",

"package_weight": "2",

"status": "active"} ]

校验逻辑：

1、unit_count、unit_count_type_value、unit_count_type_text必填校验， unit_count和unit_count_type是否必填，要基于api- arise.category.attributes.list返回中`required`来判断；

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1709169567261-efe3e159-a85a-4965-8b8a-18dff9f23681_1709530992220__5Aea.png)

  


2、unit_count_type_value与unit_count_type_text是否对应得上，unit_count_type_text对应类目属性接口出参中的attribute_list#values#name字段，unit_count_type_value对应类目属性接口出参中的attribute_list#values#id字段；

3、unit_count非纯数字校验；

示例，某件商品的某个sku为120ml，unit_count_type_text需要选择'Milliliters'，unit_count_type_value选择'2002093035'，unit_count填入120；

  


#### 3.3、查询商品

api：arise.product.query

api新增字段unit_count、unit_count_type_value、unit_count_type_text，均位于product#product_sku_list层级下，与新发编辑接口入参相似的结构。
