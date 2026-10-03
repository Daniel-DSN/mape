# 巴西海外仓POP认证配-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2014
- **Section**: All Announcements
- **docId**: 2014
- **Author**: WB01077531
- **Last modified**: 2026-01-20 16:23:40
- **Views**: 3867

---

巴西海外仓POP认证配-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

  1. **项目背景** ：在巴西海外仓POP业务模式下，平台推出了巴西海外仓POP的本地平台物流能力，推动本地消费者&商家体验提升。未来平台会不断拓展，以扩大官方配服务范围，惠及更多商家&消费者。
  2. **业务需求** ：上线官方配能力对商家发货台有接口改造，需要对接ISV方便商家发货。
  3. **影响：** 如ISV未对接平台物流线路的API接口，则使用此ISV的商家将无法使用官方配线路发货。官方配线路是平台官方推出的物流能力(在赔付、价格、时效等都有优势） ，未来平台将有一系列运营计划，期望ISV伙伴尽快对接



# 2、时间节奏

2.1、项目范围：巴西海外仓POP

2.2、AE卖家工作台上线时间：AE端面未开发

2.3、ISV灰测逻辑：

无灰测逻辑，接口能力已上线，ISV可以进行接入开发。

2.4、API上线时间（ISV可以正式调用的时间）：1月6日

2.5、ISV不改造对商家的具体影响：巴西海外仓POP的发货能力在AE端面未开发，此次仅开放了ISV的发货接口，强依赖ISV的对接，否则巴西海外仓POP的商家都无法使用平台配线路

# 3、API及改动点

## 3.1技术流程图/卖家工作台DEMO

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1768897352571-1ea00752-47ea-4feb-9d04-f29bebe549e5.png)

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/svg/21756395/1768897352522-c6661cef-396d-40fd-8be9-b0d9f7e92e2d.svg)

## 3.2API介绍

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 查询交易订单详情| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 子单extend_map中增加 "sendGoodsCountryCode":"BR"用以判断巴西海外仓订单  
2| 信息发票信息查询| aliexpress.trade.tax.invoice.queryBrazilInvoiceInfo| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.invoice.queryBrazilInvoiceInfo&methodType=GET/POST|   
  
3| 发票上传| aliexpress.trade.tax.invoice.UploadBrazilInvoice| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.invoice.UploadBrazilInvoice&methodType=GET/POST|   
  
4| 原跨境线下声发接口| aliexpress.logistics.order.shipment| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=remove_interception_new&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST| 新增校验1、如果用此接口发认证配线路，会报错2、巴西海外仓认证配订单只能发一个包裹  
5| 原跨境线下修改声发接口| aliexpress.logistics.order.modifyshipment| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=remove_interception_new&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST|   
  
6| 原跨境询盘接口（非巴西海外仓可用线路查询接口）| aliexpress.logistics.service.query| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=remove_interception_new&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST|   
  
7| 巴西海外仓可用线路查询接口| aliexpress.asf.package.shipping.service.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)|   
  
8| 巴西海外仓打包接口| aliexpress.asf.local2local.split.quantity.rts.pack| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)|   
  
9| 巴西海外仓发货接口| aliexpress.asf.platform.logistics.rts| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)|   
  
10| 巴西海外仓查询面单接口| aliexpress.asf.platform.logistics.document.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)|   
  
11| 巴西海外仓查询包裹接口| aliexpress.asf.fulfillment.package.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)|   
  
12| 巴西海外仓取消包裹接口| aliexpress.asf.platform.logistics.repack| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)|   
  
13| 不可达偏好设置接口| aliexpress.asf.local.unreachable.preference.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)|   
  
14| 不可达偏好查询接口| aliexpress.asf.local.unreachable.preference.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)|   
  
  
# 3\. **接口说明**

##  3.1. **包裹可用物流服务查询**

###  3.1.1. **接口说明**

· 通过此接口查询某个巴西海外仓订单包裹的可用发货线路，当商家需要对某个订单进行打包时，可以传入包裹中的交易主单，交易子单列表，接口将返回此包裹可用的发货线路列表

### 3.1.2. **接口入参 & 出参**

api path:aliexpress.asf.package.shipping.service.get

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)

## 3.4. **RTS打包**

###  3.4.1. **接口说明**

· 您可以通过此接口使用平台物流线路进行线上打包操作，支持子单选择数量进行打包

### 3.4.2. **接口入参 & 出参**

api:aliexpress.asf.local2local.split.quantity.rts.pack

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)

API参数名称| 参数类型| 必须| 示例值| 参数规则| 描述  
---|---|---|---|---|---  
sellerId| String| true| sellerId|   
| 商家id  
tradeOrderId| Number| true| tradeOrderId|   
| 交易单  
tradeOrderItemSupportItemDTOS| Object[]| true| tradeOrderItemSupportItemDTOS|   
| 子单信息  
-tradeOrderItemId| Number| true| tradeOrderItemId|   
| 交易子单号  
-quantity| Number| true| quantity|   
| 数量  
addressId| Number| true| addressId|   
| 揽收地址id  
refundAddressId| String| false| refundAddressId|   
| 退货地址id  
sendOption| String| false| sendOption|   
| 上门揽收：DOOR_PICKUP自送：SELF_SEND  
solutionCode| String| false| AE_XX|   
| 线路编码  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"addressId": 3000334995002,

"locale": "en_US",

"refundAddressId": 3000354966022,

"sellerId": 2711135006,

"sendOption": "SELF_SEND",

"tradeOrderId": 8203371802186440,

"solutionCode": "AE_XX",

"tradeOrderItemSupportItemDTOS": [

{

"quantity": 1,

"tradeOrderItemId": 8203371802196440

}

]

}

]

## 3.5. **RTS发货**

###  3.5.1. **接口说明**

· 您通过调用发货rts接口对线上发货模式中已打包的包裹进行发货操作，触发rts后，菜鸟4pl上门揽收，通过【RTS打包】接口中返回的包裹id，对当前包裹进行线上打包操作。

### 3.5.2. **接口入参 & 出参**

api path:aliexpress.asf.platform.logistics.rts

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)

## 3.6. **查询面单信息**

###  3.6.1. **接口说明**

· 通过此接口您可以查询已打包订单的面单信息进行打印贴箱

### 3.6.2. **接口入参 & 出参**

api path:aliexpress.asf.platform.logistics.document.query

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)

## 3.7. **取消包裹**

###  3.7.1. **接口说明**

· 您可以通过调用此接口对线上发货 - 打包的包裹进行取消

### 3.7.2. **接口入参 & 出参**

api path:aliexpress.asf.platform.logistics.repack

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)

## 3.12. **查询包裹列表**

###  3.12.1. **接口说明**

1、通过该接口您可以查询到平台配，认证配包裹的运单号，揽收商，配送商信息

2、若传入时间，则开始时间和结束时间都为必填

3、接口最大支持查询90天的数据，最多一次性查询50个包裹

### 3.12.2. **接口入参 & 出参**

api:aliexpress.asf.fulfillment.package.query

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)

## 3.13. **不可达偏好设置**

###  3.13.1. **接口说明**

  1. 您可以通过该接口设置不同国家不可达偏好处理方式：销毁/退回
  2. 当处理方式为退回时必传退回门槛金额及币种



### 3.13.2. **接口入参 & 出参**

api:aliexpress.asf.local.unreachable.preference.update

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)

## 3.14. **不可达偏好查询**

###  3.14.1. **接口说明**

  1. 您可以通过该接口查询当前商家设置的不可达偏好处理方式
  2. 不传国家编码将返回当前商家所有处理方式



### 3.14.2. **接口入参 & 出参**

api:aliexpress.asf.local.unreachable.preference.query

[https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)
