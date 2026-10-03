# APL平台物流项目二期-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9955
- **Section**: All Announcements
- **docId**: 9955
- **Author**: WB01077531
- **Last modified**: 2026-09-07 10:56:40
- **Views**: 2168

---

APL平台物流项目二期-ISV技术手册

---

## 中文原文

前序参考公告：[【平台物流项目】APL平台物流—交易单&询盘&发货——ISV技术手册](https://open.aliexpress.com/announcement/index.htm?spm=a2o9m.11193495.0.0.1ec56ec6KRjbdr#/announcement/detail?id=3042&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=ovs90m)

# 1、业务背景和价值

为保障消费者的履约体验，确保消费者下单时感知的物流服务，与商家实际发货的物流服务匹配，平台已在7月10日发布《[跨境POP平台物流APL-商家降级发货治理沟通-公告](https://csp.aliexpress.com/m_apps/message/notice?spm=a2g3i._m_apps_logistics_logistics_center.0.0.7ba323f1iGaJIe&lang=zh_CN&channelId=2001&categoryId=9999&subCategoryId=8888&msgId=17495&gmtCreate=1783677612127)》，针对其中的以下发货不规范行为，将按照《[全球速卖通发货管理规范](https://rule.aliexpress.com/rule-channels/36963666/124459802)》中，“违背发货承诺-未按约定线路发货”违规处理措施，

降级发货行为| 行为解释| 治理措施| 整改/应对方案  
---|---|---|---  
①| 下单有标线路，发货无标线路| 买家下单线路为平台推荐/商家优选/官方优选线路，但商家实际发货时改为无标线路| 平台将会按照[全球速卖通发货管理规范](https://rule.aliexpress.com/rule-channels/36963666/124459802)中的“违背发货承诺-未按约定线路发货”违规情形执行违约金扣罚。| 立即检查运费模板，移除无标线路，仅保留平台推荐/官方优选/商家优选线路；同时在发货时务必选择有标线路发货  
②| 下单非自定义线路，发货转自定义线路| 买家下单线路非卖家自定义线路，但商家实际发货时改为自定义线路| 如需使用自定义线路，请在运费模板中配置自定义线路，使买家下单时即选择自定义线路。举例：运费模板配无忧标准，买家下单无忧标准，卖家发自定义线路，将被处罚  
  
无标线路，即下文提到的**「劣质线路」。** 以上违规行为中，提到的平台推荐/商家优选/官方优选，以及无标线路「即其他线路/劣质线路」，如何识别，下方接口内容，会有说明。

# 2、时间节奏

2.1、项目范围：

商家范围：中国主体商家

商家后台：[https://csp.aliexpress.com/](https://csp.aliexpress.com/)

业务范围：跨境POP（中国 to 全球），不涉及from非中国的本地发货

订单范围：APL订单（查交易订单的extend_map中fft_isApl#1）

2.2、AE卖家工作台上线时间：2026年8月27日

2.3、API上线时间（ISV可以正式调用的时间）：2026年9月4日

2.4、ISV不改造对商家的具体影响：**可以正常发货，但商家发**** _劣质线路_****可能会受到处罚。**

2.5、其他注意事项，如有请补充：

  * 建议优先使用订单线路发货；如要更换线路发，请务必在提交创单接口、提交声明发货接口前，查对应的询盘接口获取可发货的线路列表，以及线路的时效层级、质量等级。



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

### **需求内容**

  1. 在声明发货前，查询新的询盘接口，获取** _可用线路_** 和** _线路的APL时效层级、质量等级_** 。
  2. 尽量不要使用劣质线路发货，避免商家被处罚。


  1. 在声明发货时，请勿使用与订单 _相同或更低时效等级_ 里的**「劣质线路」** 发货，否则商家会被处罚。（当前，APL订单在前序环节，消费者下单是无法下到劣质线路的）
  2. 针对**「劣质线路」** 请给商家做醒目的异常提醒，排序可放在可用线路的最后。如若一定要用同层级内的**「劣质线路」** 发货，不会被平台拦截，但商家后续可能会被处罚。  
提醒文案如：** __线路风险高，服务质量较差，请谨慎选择！__**  
提示样式如：  

  3. 特别的，** _Other层级的线路_** 仅限订单线路是Other时可发货使用，下单非Other换发Other也会受到处罚。



### **处罚细则**

平台处罚规则公告：[https://rule.aliexpress.com/rule-channels/36963666/124459802](https://rule.aliexpress.com/rule-channels/36963666/124459802)，具体见【违背发货承诺-未按约定线路发货】部分。

**一、劣质处罚**

  1. 使用与订单相同或更低APL时效层级里的「劣质线路」发货，商家会被处罚。
  2. 若使用更高时效层级的「劣质线路」不会处罚。



**二、Other线路处罚** （当前线上已有规则）

  1. 下单线路为Other层级，使用other层级的线路不会处罚
  2. 下单线路不是other线路，使用other层级线路会被处罚



### ** _时效层级_** 如何获取？高低**如何判断？**

针对APL子订单，可查询盘接口获取可发货的线路列表，以及每条线路的APL时效等级。具体含义如下：

  * APL时效层级优先级（高→低）： _FAST（快速）_ >_MODERATE（标准）_ >_SLOW（经济（原简易））_ >_SLOWEST（经济）_ >_OTHER（其他）_
  * OTHER层级：仅部分商家/订单有可用线路返回



### **线路**** _质量等级_****如何判断？哪些算劣质线路？**

针对APL子订单，可查询盘接口获取可发货的线路列表，以及每条线路的APL质量等级。

其中返回值为BAD的是劣质线路，即无标线路。（根据订单具体信息动态计算，周期更新，不建议缓存离线数据）

## 3.2 API介绍

### **改动一：APL平台物流相关接口****改动****，** 可调用时间：2026年8月28日

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 根据交易单查询可用物流方案（询盘接口）| aliexpress.logistics.service.query| https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=apl_shipping&_pluginSafe_=yes&_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST| 新增返回字段apl_level_code_ori：APL线路的**时效层级** 枚举

  * FAST（快速）
  * MODERATE（标准）
  * SLOW（经济（原简易））
  * SLOWEST（经济）
  * OTHER（其他）

  
2| 子单，声明发货-询盘接口| aliexpress.logistics.asf.shipment.inquiry.solution| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cU08ekj#/api?cid=20892&path=aliexpress.logistics.asf.shipment.inquiry.solution&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cU08ekj#/api?cid=20892&path=aliexpress.logistics.asf.shipment.inquiry.solution&methodType=GET/POST)| 新增接口能力，可根据传入订单信息来by单查询可用线下发货线路信息。如果不传订单信息查询，能力和aliexpress.logistics.redefining.listlogisticsservice一致，为列出平台所支持的所有线下发货物流线路。后续aliexpress.logistics.redefining.listlogisticsservice接口将下线，请切换为该接口能力。详情见下面改动点二部分  
3| 子单，声明发货-提交接口| aliexpress.logistics.order.shipment| https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=apl_shipping&_pluginSafe_=yes&_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST| 无协议改动，声发的时候如果是apl子单，会根据子单上面的【单品单件】【长宽高重】过apl线路规则  
4| 子单，修改声明发货-提交接口| aliexpress.logistics.order.modifyshipment| https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=apl_shipping&_pluginSafe_=yes&_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST| 无协议改动，声发的时候如果是apl子单，会根据声发的子单上面的【单品单件】【长宽高重】过apl线路规则  
  
### **改动二：老声明发货询盘API接口****下线****，****执行时间：2026年12月15日**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 【列出平台所支持的物流服务列表】| aliexpress.logistics.redefining.listlogisticsservice| https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=apl_shipping&_pluginSafe_=yes&_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222#/api?cid=20892&path=aliexpress.logistics.redefining.listlogisticsservice&methodType=GET/POST| **下线** 请尽快替换到接口（待上线）：aliexpress.logistics.asf.shipment.inquiry.solution（该接口请求参数不传订单信息查询，能力和aliexpress.logistics.redefining.listlogisticsservice一致，为列出平台所支持的所有线下发货物流线路）​
