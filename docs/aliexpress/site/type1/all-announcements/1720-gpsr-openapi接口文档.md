# GPSR OpenAPI接口文档

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1720
- **Section**: All Announcements
- **docId**: 1720
- **Author**: WB01692671
- **Last modified**: 2024-11-19 15:28:22
- **Views**: 8456

---

GPSR OpenAPI接口文档

---

## 中文原文

# 一、背景

  


欧盟《通用产品安全条例》（“GPSR”）将于2024年12月13日起施行，要求所有进入欧盟市场的实物产品必须符合安全标准。

商家在合规&风控要求的欧盟屏蔽时间前未将上述信息和资质提交，或提交不完整，资质不合格，将**被风控下架。**

#   


#  二、时序图

##   


## 2.1 商家提交欧盟责任人、制造商信息

通过CSP提交欧盟责任人和制造商信息，审核通过后即可在商品中选择。

##   


## 2.2 发品

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1730183092919__mvMK.png)

# 三、详细接口

  


新增的接口，以及现有接口的改造预计10月31日上线，您当前可以熟悉整个文档内容，做下前置准备工作。

##   


## 3.1 欧盟责任人查询接口

API：arise.merchant.msr.list

入参要求：

入参| 类型| 含义  
---|---|---  
channel| String| 渠道（可以在这个API中查询：global.seller.relation.query）。目前接口只支持 ARISE_ES  
channel_seller_id| Number| 渠道seller id （可以在这个API中查询：global.seller.relation.query）  
page_num| Number| 页码  
page_size| Number| 每页返回条数  
  
  


出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"arise_merchant_msr_list_response": {

"data": {

"item": [

{

"name": "1234",

"id": 42002

}

]

},

"total_count": 1,

"cur_page": 1,

"page_size": 10,

"request_id": "2102e76417288975543074945"

}

}

##   


## 3.2 制造商查询

API：arise.merchant.manufacture.list

  


入参要求：

入参| 类型| 含义  
---|---|---  
channel| String| 渠道（可以在这个API中查询：global.seller.relation.query）。目前接口只支持 ARISE_ES  
channel_seller_id| Number| 渠道seller id （可以在这个API中查询：global.seller.relation.query）  
page_num| Number| 页码  
page_size| Number| 每页返回条数  
  
  


出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"arise_merchant_manufacture_list_response": {

"data": {

"item": [

{

"name": "1234",

"id": 42002

}

]

},

"total_count": 1,

"cur_page": 1,

"page_size": 10,

"request_id": "2102e76417288975543074945"

}

}

  


## 3.3 类目资质查询接口

API：arise.category.qualifications.list

  


入参要求：

入参| 类型| 含义  
---|---|---  
channel| String| 渠道（可以在这个API中查询：global.seller.relation.query）。目前接口只支持 ARISE_ES  
channel_seller_id| Number| 渠道seller id （可以在这个API中查询：global.seller.relation.query）  
category_id| Number| 类目id  
locale| String| 语言标，非必填  
  
  


出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"arise_category_qualifications_list_response": {

"qualification_list": {

"qualification": [

{

"label": "外包装/标签实拍图-欧盟",

"type": "image",

"key": "Package_Label_Photo_EU",

"tips": "Product Label picture",

"required": false

}

]

},

"support": true,

"request_id": "2102e76417288990604115173"

}

}

##   


## 3.4 单个商品查询

API：arise.product.query

  


出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"arise_product_query_response": {

"product": {

"gmt_create": "2024-10-22 15:55:26",

"product_property_list": {

"product_property": [

{

"attr_name_id": 20000,

"attr_value_id": 6564500,

"attr_name": "tr(config_comp_name_brand)",

"attr_value": "No Brand"

}

]

},

"delivery_self": "0",

"gmt_modified": "2024-10-22 16:23:57",

"locale": "en_US",

"detail_source_list": {

"detail_source": [

{

"locale": "en_US",

"web_detail": "<p>asdasd</p>"

}

]

},

"currency_code": "EUR",

"hs_code_do": {

"text": "Other(excl. gloves, mittens, mitts)",

"hs_code": "6111209000"

},

"qualification_list": {

"qualification": [

{

"type": "image",

"value": "https://fb-es.mrvcdn.com/kf/S7d96bc9e36084d58be9a111c14f8ec88C.png",

"key": "Package_Label_Photo_EU"

}

]

},

"multimedia": {

"main_image_list": {

"string": [

"https://fb-es.mrvcdn.com/kf/S300d5d1f88f74e788f1d7f692638bfa63.png"

]

}

},

"product_sku_list": {

"product_sku": [

{

"manufacturer_id": 101,

"sku_stock": 0,

"sku_id": 2081693664121589,

"manufacturer_name": "aliexpress",

"en_responsible_name": "MCC",

"package_width": "2.00",

"package_height": "2.00",

"sku_price": "2.00",

"package_length": "2.00",

"package_weight": "2",

"en_responsible_id": 1001,

"low_stock_alert": "0",

"sku_code": "1364368959689461-1729583723959-0",

"status": "active"

}

]

},

"subject_list": {

"subject": [

{

"locale": "en_US",

"value": "testasdasdasd"

},

{

"locale": "es_ES",

"value": "Testasdasdasd"

},

{

"locale": "pt_PT",

"value": "Ensaio"

}

]

},

"category_id": 62204693,

"safety_warning": {

"safety_warnings": [

{

"locale": "en_US",

"value": "hello my test csvaaaaa how are you i am fine"

},

{

"locale": "es_ES",

"value": "Hello my test csvaaaaa, cómo está, soy bueno"

}

],

"required": "true"

},

"product_id": 1364368959689461

},

"request_id": "2102e76417295870831413522"

}

}

  


新增出参：

  1. product -> product_sku_list层级增加字段：
  2. manufacturer_id：制造商id
  3. manufacturer_name：制造商名称
  4. en_responsible_name：欧盟责任人名称
  5. en_responsible_id：欧盟责任人id
  6. product层级增加：
  7. qualification_list
  8. key：类目资质key
  9. type：image/text
  10. value：文件url
  11. safety_warning
  12. safety_warnings：产品安全警告多语言模块
  13. locale：多语言文案语种标记
  14. value：多语言内容，当只传入英语，未传入其他语种（西班牙语等）时，系统会自动翻译
  15. required，boolean类型，含义：该产品是否需要安全警告，如果为true，则safety_warnings下需要至少包含英文的安全警告内容



##   


## 3.5 新发商品

API：arise.product.create

入参新增：

  1. product -> product_sku_list层级增加字段：
  2. manufacturer_id：制造商
  3. en_responsible_id：欧代id
  4. product层级增加：
  5. qualification_list，是一个数组
  6. key：类目资质key
  7. type：image/text
  8. value：文件url，请务必转存为fb-es.mrvcdn.com域名下的文件url再上传
  9. safety_warning_module
  10. safety_warnings：产品安全警告多语言模块，是一个数组
  11. locale：多语言文案语种标记
  12. value：多语言内容，当只传入英语，未传入其他语种（西班牙语等）时，系统会自动翻译
  13. required，boolean类型，含义：该产品是否需要安全警告，如果为true，则safety_warnings下需要至少包含英文的安全警告内容，如果为false，则safety_warnings内容为空即可



  


入参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"product_property_list": 

[

{

"attr_name_id": 20000,

"attr_value_id": 6564500,

"attr_name": "tr(config_comp_name_brand)",

"attr_value": "No Brand"

}

]

,

"safety_warning_module": {

"safety_warnings": [

{

"locale": "en_US",

"value": "hello my test csvaaaaa how are you i am fine"

},

{

"locale": "es_ES",

"value": "Hello my test csvaaaaa, cómo está, soy bueno"

}

],

"required": true

},

"qualification_list": [

{

"type": "image",

"value": "https://fb-es.mrvcdn.com/kf/S430127169b22401ea6a00f8adceff074j.png",

"key": "Package_Label_Photo_EU"

}

],

"delivery_self": "0",

"gmt_modified": "2024-09-10 17:11:29",

"locale": "en_US",

"detail_source_list":[

{

"locale": "en_US",

"web_detail": "<p>test</p>"

}

]

,

"currency_code": "EUR",

"hs_code_do": {

"text": "Brushes for the application of cosmetics",

"hs_code": "9603309000"

},

"multimedia": {

"main_image_list": [

"https://fb-es.mrvcdn.com/kf/S430127169b22401ea6a00f8adceff074j.png"

]

}

,

"product_sku_list": [

{

"manufacturer_id":1001,

"en_responsible_id":1001,

"sku_discount_price": "99.00",

"sku_stock": 50,

"unit_count_type_text": "Liters",

"sku_id": 2079872740676129,

"package_width": "1.00",

"package_height": "1.00",

"sku_property_list": [

{

"sku_property_value": "50",

"sku_property_name": "size",

"property_value_id": -1,

"sku_property_id": 19447

}

]

,

"sku_price": "140.00",

"package_length": "1.00",

"package_weight": "1",

"unit_count_type_value": "2002091088",

"low_stock_alert": "10",

"unit_count": "1.000",

"status": "inactive"

},

{

"manufacturer_id":1001,

"en_responsible_id":1001,

"sku_discount_price": "90.00",

"sku_stock": 100,

"unit_count_type_text": "Liters",

"sku_id": 2079872740680225,

"package_width": "1.00",

"package_height": "1.00",

"sku_property_list": [

{

"sku_property_value": "48",

"sku_property_name": "size",

"property_value_id": -2,

"sku_property_id": 19447

}

]

,

"sku_price": "100.00",

"package_length": "1.00",

"package_weight": "1",

"unit_count_type_value": "2002091088",

"low_stock_alert": "10",

"unit_count": "1.000",

"status": "active"

},

{

"manufacturer_id":1001,

"en_responsible_id":1001,

"sku_discount_price": "100.00",

"sku_stock": 50,

"unit_count_type_text": "Liters",

"sku_id": 2079872740684321,

"package_width": "1.00",

"package_height": "1.00",

"sku_property_list": [

{

"sku_property_value": "46",

"sku_property_name": "size",

"property_value_id": -3,

"sku_property_id": 19447

}

]

,

"sku_price": "150.00",

"package_length": "1.00",

"package_weight": "1",

"unit_count_type_value": "2002091088",

"low_stock_alert": "10",

"unit_count": "1.000",

"status": "active"

},

{

"manufacturer_id":1001,

"en_responsible_id":1001,

"sku_discount_price": "100.00",

"sku_stock": 50,

"unit_count_type_text": "Liters",

"sku_id": 2079973099045409,

"package_width": "1.00",

"package_height": "1.00",

"sku_property_list": [

{

"sku_property_value": "44",

"sku_property_name": "size",

"property_value_id": -4,

"sku_property_id": 19447

}

]

,

"sku_price": "150.00",

"package_length": "1.00",

"package_weight": "1",

"unit_count_type_value": "2002091088",

"low_stock_alert": "0",

"unit_count": "1.000",

"status": "inactive"

}

]

,

"subject_list": [

{

"locale": "en_US",

"value": "test jinbian 01 update"

},

{

"locale": "es_ES",

"value": "Prueba jinbian 01"

}

]

,

"category_id": 62208628,

"product_id": 1362650284036641

}

##   


## 3.6 编辑商品

API：arise.product.update

改动与新发商品一致

#   


# 四、问题咨询通道

关于openApi接入，各位ISV伙伴遇到任何问题，可以在开放平台提交工单进行咨询，问题分类选择"Miravia跨境"。

  


开放平台：https://open.aliexpress.com/?spm=a2o9m.11193531.0.0.559a4bd6Aufdyp

﻿﻿﻿

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1730183117254__3wrk.png)
