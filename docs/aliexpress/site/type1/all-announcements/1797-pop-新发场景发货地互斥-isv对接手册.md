# POP-新发场景发货地互斥-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1797
- **Section**: All Announcements
- **docId**: 1797
- **Author**: WB855413
- **Last modified**: 2025-03-11 10:52:24
- **Views**: 4305

---

POP-新发场景发货地互斥-ISV对接手册

---

## 中文原文

# 一、业务背景和价值

  


为维护速卖通平台有序、健康、公平的市场环境，规范跨境自运营卖家服务履约行为，提升消费者体验，促进更多交易机会。速卖通平台特发布《全球速卖通商品发货地属性变更规则》。修改并优化了跨境POP的商品发货地属性的填写逻辑。

对商家权益影响：针对海外发货，商品如满足如下三个条件：海外发货、单品包邮、支持Free Returns，会针对商品增加LOCAL+标识。以提醒消费者对应的服务心智。

变更后，**新发场景下** ，**同一个商品不可同时勾选中国大陆和非中国大陆的发货地，针对需要多个发货地一盘货管理的商家，可以根据SKU编码进行库存等相关数据的关联** 。

此外提醒，商品的发货地与物流模版的发货地应保持一致，如无一致发货地的物流模版，需要新建物流模版。

  


  


# 二、时间节奏

  


1、项目范围：**POP跨境商家，包含纯POP商品和半托管商品**

2、卖家工作台及API上线时间：3月4日

3、重要时间节点：

**卖家工作台计划3月4日上线此功能并同时发布API，****预计3月13日****对全量商家开放此功能，期望ISV伙伴在3月19日完成相关改造，否则3月20日起商家在ERP新发品时候，如果一个品既包含中国大陆又包含非中国大陆发货地，会发生报错阻断发品。**

  


#   


#  三、API及改动点

  


三个新发相关的接口受影响，pop新发接口内部逻辑增加发货地cn和非cn的互斥的校验，半托管新发一阶段草稿接口内部逻辑增加仅支持cn发货地的校验。

  


存量商品编辑或半托管存量商品升级不受影响，没有本次新增的发货地校验。

  


序号| API名称| path| url  
---|---|---|---  
1| pop商品发布新接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)  
2| pop商品发布老接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)  
3| 半托管新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)  
  
  


###   


### 关键数据

发货地sku_property_id：200007763

中国property_value_id:

  1. 中国大陆：201336100
  2. 中国大陆（待下线1）: 201441035



  


###   


### pop商品发布接口

pop新发商品时不支持同时选择中国大陆和非中国大陆的发货地。

  


拦截报错示例：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1741660726714__BlF0.png)

  


###   


### 半托管新发一阶段草稿接口

半托管新发历史是支持中国、俄罗斯、乌兹、中东五国等发货地，目前仅支持中国大陆发货地。

  


拦截报错示例：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1741660734799__ZoBi.png)
