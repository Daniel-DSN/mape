# POP-编辑场景发货地互斥-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1825
- **Section**: All Announcements
- **docId**: 1825
- **Author**: WB01355117
- **Last modified**: 2025-06-26 18:34:19
- **Views**: 8894

---

POP-编辑场景发货地互斥-ISV对接手册

---

## 中文原文

# 一、业务背景和价值

为维护速卖通平台有序、健康、公平的市场环境，规范跨境自运营卖家服务履约行为，提升消费者体验，促进更多交易机会。速卖通平台特发布《全球速卖通商品发货地属性变更规则》： <https://rule.aliexpress.com/rule-channels/36963666/208748145>。修改并优化了跨境POP的商品发货地属性的填写逻辑。

对商家权益影响：针对非中国大陆发货，商品如满足如下三个条件：海外发货、单品包邮、支持Free Returns，会针对商品增加LOCAL+标识，以提醒消费者对应的服务心智。

# 二、时间节奏

1、项目范围：**POP跨境商家，纯POP商品**

2、灰测方案

1）卖家工作台节奏

计划4/17商家工作台功能发布开始灰度，5/15针对全量商家上线web端功能。

2）isv节奏

**时间**| **节点 &动作**  
---|---  
4/24，5/6，5/8，5/13| 需要在此4天的每天16:00前提供参与测试的商家店铺CN ID给到赵耀，以便实测功能可用性  
5/15| 平台会针对全部商家上线校验功能，**isv务必在此前完成开发，如未完成开发，命中校验场景的编辑会报错** 。（举例原商品为中国大陆发货地，通过ERP变更为中国大陆和西班牙发货地时会报错，不可选择2个发货地，除非此商品历史已经存在2个发货地）  
  
4、注意事项

1）商家使用编辑功能时候，除发货地以外的其他功能不会受到影响

2）商品编辑场景下，如商品历史为单一中国大陆或者单一非中国大陆发货地或者无发货地，不可同时再勾选中国大陆和非中国大陆的发货地。如果商家需要中国大陆和非中国大陆两种发货模式，需要发布2个商品，此时可以根据SKU编码进行库存关联以实现一盘货库存管理。

3）商品编辑场景下，如商品历史为一中国大陆或者和中国大陆发货地同时存在，则不受影响

4）商品的发货地与物流模版的发货地应保持一致，如无一致发货地的物流模版，需要新建物流模版。

5）对商提醒文案，建议isv放置此提醒在发货地选择的地方：

AliExpress要求同一商品中国大陆发货地不可和非中国大陆发货地同时选择，否则商家会失去后续本地发货标识带来的流量支撑，建议从新选择发货地，具体可查看《全球速卖通商品发货地属性变更规则》。

# 三、API及改动点

两个商品全量编辑接口受影响, 部分编辑类接口无改动无影响。pop全量商品编辑接口内部，针对存量商品未填写发货地/仅cn发货地/仅海外发货地的场景，后续编辑增加发货地cn和非cn的互斥的校验，若存量商品发货地已经同时存在cn发货地和非cn发货地，则不做拦截校验。

序号| API名称| path| url  
---|---|---|---  
1| pop商品编辑老接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)  
2| pop商品编辑新接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)  
  
  


### 关键数据

发货地sku_property_id：200007763

中国property_value_id对应的两个值:

  1. 201336100
  2. 201441035



  


### pop商品编辑接口

存量商品未填写发货地/仅cn发货地/仅海外发货地，再次编辑时，不支持同时选择中国大陆和非中国大陆的发货地。

拦截报错示例：

![](https://cdn.nlark.com/yuque/0/2025/png/40878422/1744105690194-eb6c00f1-724c-4b97-9fb0-66d1c6c1d0be.png)

###
