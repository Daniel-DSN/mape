# Platform logistics OpenAPI Integration Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1609
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Order and Fulfill
- **docId**: 1609
- **Author**: WB01077531
- **Last modified**: 2026-01-20 15:45:51
- **Views**: 4449

---

Platform logistics OpenAPI Integration Guide

# 1\. **Overview**

This document describes how to integrate the OpenAPI operations for accessing the logistics workbench of the AliExpress platform. 

# 2\. Shipping operation process

### 2.1.1. Offline declaration of shipment：

### **![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1758771300884-f3d0af4e-f20a-4aee-af3f-672a17d96176.jpeg)**2.1.2. Online declaration of shipment：

# **![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1763625669729-d1719a56-c97a-4cdc-ae58-6d359fa218a9.jpeg)**3.**API Interface (Endpoint)**

##  3.1. **Query available logistics services**

###  3.1.1. **Interface description**

· This interface is used to query the available shipping routes for a package. When you package for an order, input the primary order ID and suborder ID included in the package. The interface will return the shipping routes that are available for the package.

· When you use the AliExpress logistics service, this interface is optional.

· When you use the DBS mode for delivery, this interface is required.

### 3.1.2. **Request parameters & response parameters**

api path:aliexpress.asf.package.shipping.service.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)

## 3.2. **Query logistics information of orders**

###  3.2.1. **Interface description**

· This interface is used to query logistics information of orders, including the routes used for delivering packages of suborders in an order, the route level, and whether the delivery mode is the DBS mode or platform logistics mode.

· This interface is optional.

### 3.2.2. **Request parameters & response parameters**

api path:aliexpress.asf.order.shipping.service.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST)

## 3.3. **Query merchant addresses**

###  3.3.1. **Interface description**

· This interface is used to query the collection address and return address that you record on the AliExpress platform. The value of the addressId parameter returned by this interface indicates the collection address and can be used as the value of the corresponding request parameter of the interface for packaging described in [3.4]. You can call the packaging interface to create a logistics order on AliExpress. The logistics service personnel will collect the package at the collection address you specified on the platform.

· This interface is required.

### 3.3.2. **Request parameters & response parameters**

api path:aliexpress.asf.seller.address.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST)

## 3.4. **Packaging**

###  3.4.1. **Interface description**

· You can use the platform logistics line to perform online packaging operations through this interface. It supports sub-order selection of quantity for packaging. 

· This interface is a required access interface

· Only platform logistics route packaging is supported

### 3.4.2. **Request parameters & response parameters**

pi:aliexpress.asf.local2local.split.quantity.rts.pack

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cdtKRRd&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)

API参数名称| 参数类型| 必须| 示例值| 参数规则| 描述  
---|---|---|---|---|---  
sellerId| String| true| sellerId|   
| sellerId  
tradeOrderId| Number| true| tradeOrderId|   
| tradeOrderId  
tradeOrderItemSupportItemDTOS| Object[]| true| tradeOrderItemSupportItemDTOS|   
| Sub-order information  
-tradeOrderItemId| Number| true| tradeOrderItemId|   
| tradeOrderItemId  
-quantity| Number| true| quantity|   
| quantity  
addressId| Number| true| addressId|   
| Collection address id  
refundAddressId| String| false| refundAddressId|   
| Return address id  
sendOption| String| false| sendOption|   
| Door pickup: DOOR_PICKUP; Self delivery: SELF_SEND   
solutionCode| String| false| AE_XX|   
| Line code  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"addressId": 3000334995002,

"locale": "en_US",

"refundAddressId": 3000354966022,

"sellerId": 2711135006,

"sendOption": "SELF_SEND",

"tradeOrderId": 8203371802186440,

"solutionCode":"AE_XX",

"tradeOrderItemSupportItemDTOS": [

{

"quantity": 1,

"tradeOrderItemId": 8203371802196440

}

]

}

]

## 3.5. **Ship a package**

###  3.5.1. **Interface description**

· In online shipping mode, you call the rts interface to ship a package that has been packaged. After the rts operation is triggered, the 4PL service provider of Cainiao will collect the package at the collection address you specified. You need to use the package id returned by the [packaging] interface as the value of the corresponding request parameter to call the rts interface.

· This interface is required.

· Only platform logistics route packaging is supported

### 3.5.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.rts

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)

## 3.6. **Query waybill information**

###  3.6.1. **Interface description**

· This interface is used to query the information about the waybill of a package. You need to print the waybill and attach it to the exterior of the package.

· This interface is required.

### 3.6.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.document.query

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)

## 3.7. **Cancel a package**

###  3.7.1. **Interface description**

· This interface is used to cancel an online shipping-packaging order.

· This interface is required.

### 3.7.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.repack

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)

## 3.8. **DBS packaging and shipping**

###  3.8.1. **Interface description**

· This interface is used for DBS. Before you call this interface, call the interface described in 3.1 to query the available logistics services for the package, and use the logistics service code (shipmentProviderCode) of an available logistics service as the value of the corresponding request parameter to call this interface.

· When you use the DBS mode, this interface is required.

### 3.8.2. **Request parameters & response parameters**

api path:aliexpress.asf.dbs.declareship

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST)

## 3.9. **DBS packaging and shipping - supports splitting sub-orders**

###  3.9.1. **Interface description**

· Through this interface, you can perform merchant self-shipment for orders. Before calling this interface, please first call Interface 3.1 to query the available logistics services for the packages to be packed, and use the logistics service code (shipmentProviderCode) queried in Interface 2.1 as the input parameter of this interface.

· When you use the DBS mode for shipping, this interface is a mandatory access interface

· This interface supports splitting sub-orders into multiple packages for shipment

### 3.9.2. **Interface input parameters & output parameters**

api path:aliexpress.asf.local2local.sub.declareship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cqSiP5F&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST)

## 3.10. **Modify DBS shipping information**

###  3.10.1. **Interface description**

· This interface is used to modify DBS packaging and shipping information. You can change the waybill number by changing the value of trackingNumber and change the logistics service provider by changing the value of shipmentProviderCode.

· When you use the DBS mode, this interface is required.

### 3.10.2. **Request parameters & response parameters**

api path:aliexpress.asf.dbs.declare.ship.modify

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST)

## 3.11. **Pick up Order Packaging interface (Saudi Arabia only)**

###  3.11.1. ******Interface description**

· You can use this interface to package pick-up orders

### 3.11.2. ******Support country**

Saudi Arabia

### 3.11.3. **Request parameters & response parameters**

api:aliexpress.asf.local2local.self.pickup.declareship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cAnU6LA&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST)

## 3.12. **Query the list of packages**

###  3.12.1. **Interface description**

  1. Through this interface, you can obtain the tracking numbers, consignor, carrier, and delivery agent information of the packages that are matched and certified on the platform.
  2. If a time is provided, both the start time and the end time must be filled in.
  3. The interface can support the query of up to 90 days of data, and can query a maximum of 50 packages at one time.



### 3.12.2. **Request parameters & response parameters**

api:aliexpress.asf.fulfillment.package.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)

## 3.13. **Unattainable preference setting**

###  3.13.1. **Interface description**

  1. You can set the preference handling method for unreachable destinations in different countries through this interface: destruction（DESTROY） / return（UNREACHABLE_RETURN）.
  2. When the handling method is to return, the return threshold amount and currency must be transmitted.



### 3.13.2. **Request parameters & response parameters**

api:aliexpress.asf.local.unreachable.preference.update

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)

## 3.14. **Unattainable preference query**

###  3.14.1. **Interface description**

  1. You can use this interface to query the handling methods for unreachable preferences set by the current merchant.
  2. If no country code is provided, it will return all the handling methods set by the current merchant.



### 3.14.2. **Request parameters & response parameters**

api:aliexpress.asf.local.unreachable.preference.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)

---

## 中文原文

Platform logistics OpenAPI Integration Guide

# 1\. **Overview**

This document describes how to integrate the OpenAPI operations for accessing the logistics workbench of the AliExpress platform. 

# 2\. Shipping operation process

### 2.1.1. Offline declaration of shipment：

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1758771300884-f3d0af4e-f20a-4aee-af3f-672a17d96176.jpeg)2.1.2. Online declaration of shipment：

# ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1763625669729-d1719a56-c97a-4cdc-ae58-6d359fa218a9.jpeg)3\. **API Interface (Endpoint)**

##  3.1. **Query available logistics services**

###  3.1.1. **Interface description**

· This interface is used to query the available shipping routes for a package. When you package for an order, input the primary order ID and suborder ID included in the package. The interface will return the shipping routes that are available for the package.

· When you use the AliExpress logistics service, this interface is optional.

· When you use the DBS mode for delivery, this interface is required.

### 3.1.2. **Request parameters & response parameters**

api path:aliexpress.asf.package.shipping.service.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)

## 3.2. **Query logistics information of orders**

###  3.2.1. **Interface description**

· This interface is used to query logistics information of orders, including the routes used for delivering packages of suborders in an order, the route level, and whether the delivery mode is the DBS mode or platform logistics mode.

· This interface is optional.

### 3.2.2. **Request parameters & response parameters**

api path:aliexpress.asf.order.shipping.service.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST)

## 3.3. **Query merchant addresses**

###  3.3.1. **Interface description**

· This interface is used to query the collection address and return address that you record on the AliExpress platform. The value of the addressId parameter returned by this interface indicates the collection address and can be used as the value of the corresponding request parameter of the interface for packaging described in [3.4]. You can call the packaging interface to create a logistics order on AliExpress. The logistics service personnel will collect the package at the collection address you specified on the platform.

· This interface is required.

### 3.3.2. **Request parameters & response parameters**

api path:aliexpress.asf.seller.address.get

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST)

## 3.4. **Packaging**

###  3.4.1. **Interface description**

· You can use the platform logistics line to perform online packaging operations through this interface. It supports sub-order selection of quantity for packaging. 

· This interface is a required access interface

· Only platform logistics route packaging is supported

### 3.4.2. **Request parameters & response parameters**

pi:aliexpress.asf.local2local.split.quantity.rts.pack

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cdtKRRd&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)

API参数名称| 参数类型| 必须| 示例值| 参数规则| 描述  
---|---|---|---|---|---  
sellerId| String| true| sellerId|   
| sellerId  
tradeOrderId| Number| true| tradeOrderId|   
| tradeOrderId  
tradeOrderItemSupportItemDTOS| Object[]| true| tradeOrderItemSupportItemDTOS|   
| Sub-order information  
-tradeOrderItemId| Number| true| tradeOrderItemId|   
| tradeOrderItemId  
-quantity| Number| true| quantity|   
| quantity  
addressId| Number| true| addressId|   
| Collection address id  
refundAddressId| String| false| refundAddressId|   
| Return address id  
sendOption| String| false| sendOption|   
| Door pickup: DOOR_PICKUP; Self delivery: SELF_SEND   
solutionCode| String| false| AE_XX|   
| Line code  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"addressId": 3000334995002,

"locale": "en_US",

"refundAddressId": 3000354966022,

"sellerId": 2711135006,

"sendOption": "SELF_SEND",

"tradeOrderId": 8203371802186440,

"solutionCode":"AE_XX",

"tradeOrderItemSupportItemDTOS": [

{

"quantity": 1,

"tradeOrderItemId": 8203371802196440

}

]

}

]

## 3.5. **Ship a package**

###  3.5.1. **Interface description**

· In online shipping mode, you call the rts interface to ship a package that has been packaged. After the rts operation is triggered, the 4PL service provider of Cainiao will collect the package at the collection address you specified. You need to use the package id returned by the [packaging] interface as the value of the corresponding request parameter to call the rts interface.

· This interface is required.

· Only platform logistics route packaging is supported

### 3.5.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.rts

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)

## 3.6. **Query waybill information**

###  3.6.1. **Interface description**

· This interface is used to query the information about the waybill of a package. You need to print the waybill and attach it to the exterior of the package.

· This interface is required.

### 3.6.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.document.query

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)

## 3.7. **Cancel a package**

###  3.7.1. **Interface description**

· This interface is used to cancel an online shipping-packaging order.

· This interface is required.

### 3.7.2. **Request parameters & response parameters**

api path:aliexpress.asf.platform.logistics.repack

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)

## 3.8. **DBS packaging and shipping**

###  3.8.1. **Interface description**

· This interface is used for DBS. Before you call this interface, call the interface described in 3.1 to query the available logistics services for the package, and use the logistics service code (shipmentProviderCode) of an available logistics service as the value of the corresponding request parameter to call this interface.

· When you use the DBS mode, this interface is required.

### 3.8.2. **Request parameters & response parameters**

api path:aliexpress.asf.dbs.declareship

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST)

## 3.9. **DBS packaging and shipping - supports splitting sub-orders**

###  3.9.1. **Interface description**

· Through this interface, you can perform merchant self-shipment for orders. Before calling this interface, please first call Interface 3.1 to query the available logistics services for the packages to be packed, and use the logistics service code (shipmentProviderCode) queried in Interface 2.1 as the input parameter of this interface.

· When you use the DBS mode for shipping, this interface is a mandatory access interface

· This interface supports splitting sub-orders into multiple packages for shipment

### 3.9.2. **Interface input parameters & output parameters**

api path:aliexpress.asf.local2local.sub.declareship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cqSiP5F&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST)

## 3.10. **Modify DBS shipping information**

###  3.10.1. **Interface description**

· This interface is used to modify DBS packaging and shipping information. You can change the waybill number by changing the value of trackingNumber and change the logistics service provider by changing the value of shipmentProviderCode.

· When you use the DBS mode, this interface is required.

### 3.10.2. **Request parameters & response parameters**

api path:aliexpress.asf.dbs.declare.ship.modify

[https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST)

## 3.11. **Pick up Order Packaging interface (Saudi Arabia only)**

###  3.11.1. ******Interface description**

· You can use this interface to package pick-up orders

### 3.11.2. ******Support country**

Saudi Arabia

### 3.11.3. **Request parameters & response parameters**

api:aliexpress.asf.local2local.self.pickup.declareship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.39feee0cAnU6LA&_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST](https://aliyuque.antfin.com/mccnbn/do9nbf/uaswv5fmike50u8n#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST)

## 3.12. **Query the list of packages**

###  3.12.1. **Interface description**

  1. Through this interface, you can obtain the tracking numbers, consignor, carrier, and delivery agent information of the packages that are matched and certified on the platform.
  2. If a time is provided, both the start time and the end time must be filled in.
  3. The interface can support the query of up to 90 days of data, and can query a maximum of 50 packages at one time.



### 3.12.2. **Request parameters & response parameters**

api:aliexpress.asf.fulfillment.package.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)

## 3.13. **Unattainable preference setting**

###  3.13.1. **Interface description**

  1. You can set the preference handling method for unreachable destinations in different countries through this interface: destruction（DESTROY） / return（UNREACHABLE_RETURN）.
  2. When the handling method is to return, the return threshold amount and currency must be transmitted.



### 3.13.2. **Request parameters & response parameters**

api:aliexpress.asf.local.unreachable.preference.update

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)

## 3.14. **Unattainable preference query**

###  3.14.1. **Interface description**

  1. You can use this interface to query the handling methods for unreachable preferences set by the current merchant.
  2. If no country code is provided, it will return all the handling methods set by the current merchant.



### 3.14.2. **Request parameters & response parameters**

api:aliexpress.asf.local.unreachable.preference.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)
