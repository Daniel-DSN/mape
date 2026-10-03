# POP-税改相关-商品域-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1816
- **Section**: All Announcements
- **docId**: 1816
- **Author**: WB01355117
- **Last modified**: 2025-06-26 18:34:28
- **Views**: 10059

---

POP-税改相关-商品域-ISV技术手册

---

## 中文原文

# 1、业务背景

根据美国近来持续更新的关税政策，自美东时间2025年5月2日起，自中国（含香港地区）进口美国的商品将不再适用800美元免税政策，应根据不同的清关方式适用最新关税税率进行交税。为了协助您更好地适应新政策，确保生意的可持续发展，速卖通将推出系列支持方案，其中部分方案需要ISV伙伴进行技术改造，**请大家最高优先级保障，感谢大家支持！！！**

#  2、时间节奏

**部分API于4/18已发布，部分4/20晚上9点左右发布，详见3.1api列表最后一列。需要ISV伙伴430完成相关改造。**

#  3、API及改动点

**影响范围：POP，半托管**

**值枚举：**

描述| 值| 解释  
---|---|---  
不含关税报价| 1| 基于您向平台提供的商品信息及确认的海关监管属性（HTSUS编码），您的订单将按美国海关要求缴纳关税，任何关税缴纳问题及责任由您承担，包括但不限于因信息不准或虚假导致的问题，请注意确认商品相关信息的准确性及真实性。  
含关税报价| 2| 您的订单的关税申报缴纳和物流履约将由您自行处理并承担相关责任。请前往修改美国区域定价，其中区域定价的价格需为含关税价格。  
  
注意事项：

  1. 新发商品和编辑商品接口都需要改造，在4月18日至4月30日兼容期内可以不传新字段tax_type，如果不传就维持现有逻辑，商品域也不会设置任何默认值，商品上不会存计税方式信息；如果传了新字段tax_type则一定要在上述枚举值里面。4月30日之后，新发和编辑都必须传递tax_type。
  2. 美国加入了半托管，那么默认是不含关税报价，tax_type必须设置为1。
  3. 针对发货地包含CN（不设置发货地默认CN）才需要传计税方式tax_type这个字段。



## 3.1 、变更API列表

**序号**| **API名称**| **path**| **url**| **改动点**| **发布时间**  
---|---|---|---|---|---  
**1**| **pop商品查询**| **aliexpress.offer.product.query**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| **历史api，商品查询结果里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
**2**| **查询草稿箱里的产品信息**| **aliexpress.offer.draftproduct.get**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| **历史api，商品查询结果里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
**3**| **获取单个产品信息**| **aliexpress.postproduct.redefining.findaeproductbyid**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| **历史api，商品查询结果里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
**4**| **老商品编辑接口**| **aliexpress.postproduct.redefining.editaeproduct**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
**5**| **老商品发布接口**| **aliexpress.postproduct.redefining.postaeproduct**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月20日晚上**  
**6**| **新商品编辑接口**| **aliexpress.offer.product.edit**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
**7**| **新商品发布接口**| **aliexpress.offer.product.post**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月20日晚上**  
**8**| **半托管商品新发一阶段pop信息草稿保存接口**| **aliexpress.offer.pop.choice.draft.post**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月20日晚上**  
**9**| **半托管商品草稿编辑接口**| **aliexpress.draft.product.edit**| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| **历史api，商品编辑入参里面新增字段tax_type，表示商品的计税方式**| **4月18日**  
  
##  3.2、主要流程

### 3.2.1、商品发布

**流程图**

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1745490910388-949f0837-06d6-4439-a5f4-d69170393e87.png)

####  涉及接口

aliexpress.postproduct.redefining.postaeproduct  
---  
aliexpress.offer.product.post  
aliexpress.offer.pop.choice.draft.post  
  
参的aeop_a_e_product字段新增tax_type字段表示当前商品报价是否含税。

取值为枚举，见上面枚举表格。

### 3.2.2 商品编辑

**流程图**

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1745490938974-8f208465-0deb-4b20-ad48-86ab7d04d16d.png)

  


####  涉及接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.offer.product.edit  
aliexpress.draft.product.edit  
  
参的aeop_a_e_product字段新增tax_type字段表示当前商品报价是否含税。

取值为枚举，见上面枚举表格。

### 3.2.3、商品查询

#### 涉及接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
  
出参的新增字段tax_type表示当前商品的报价是否含税，返回的值和上述枚举一样，当美国为半托管时，该字段返回为空。

# 卖家工作台测试

测试类目：所有类目都支持。

![](https://cdn.nlark.com/yuque/0/2025/png/1844917/1744872984911-750951a1-bfc2-45f2-9d3b-6a6ac590adcf.png)
