# Logistic Api Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1803
- **Section**: Open Platform / Overseas Developers / AliExpress Direct Guide
- **docId**: 1803
- **Author**: WB01077531
- **Last modified**: 2026-01-13 17:07:04
- **Views**: 3037

---

# 一、Business background and value

To further enhance the shopping experience of consumers and meet the diverse demands of merchants in their operations on AliExpress, the overseas hosting project has now launched a full-scale recruitment drive. Against this backdrop, it is necessary for ISV partners to actively participate in the development of relevant functions to ensure that merchants can smoothly carry out overseas hosting business.

# 二、Shipping operation process

### Offline declaration of shipment：

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1758771300884-f3d0af4e-f20a-4aee-af3f-672a17d96176.jpeg)Online declaration of shipment：

# ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1763625669729-d1719a56-c97a-4cdc-ae58-6d359fa218a9.jpeg)三、API-related

##  1\. The shipping route can be checked

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)

### 1.1. Interface description

  1. Through this interface, the available shipping routes for a certain order can be queried. When a merchant needs to package a certain order, they can pass in the main transaction order and the corresponding sub-transaction order list, and the interface will return the list of available shipping routes for this order
  2. This interface is a mandatory access interface
  3. The available line type is deliveryMode = DBS/ONLINE. When it returns that DBS only supports offline shipping and the ONLINE type line only supports online shipping mode, an online shipping interface needs to be used



### 1.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.shipping.service.get

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
tradeOrderItemIdList  
| List| True| A collection of trading sub-order numbers  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--shipmentProviderDTOList  
| List| shipmentProviderDTOList  
\---shipmentProviderName| String| Line name  
\---shipmentProviderCode| String| Line code  
\---deliveryMode| String| Line type  
\---carrierInfoDTOList| List| List of carriers  
\----carrierName| String| Name of the carrier  
\----carrierCode| String| Carrier code  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
# Offline delivery

## 1\. Offline bulk declaration of shipment

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST)

### 1.1. Interface description

  1. Low through this interface you can order for statement delivery, call this interface, please call aliexpress. Asf. Local. Supply. Shipping. Service. Get interface queries available logistics packaging order lines, Take the line code (shipmentProviderCode) queried from the interface as the input parameter shippingServiceCode of this interface
  2. When you use the offline shipping mode for shipping, this interface is a mandatory connection interface



### 1.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.batch.declareship

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
declareShipOpenRequestList  
| List| True| declareShipOpenRequestList  
-tradeOrderId  
  
| Number| True| Trading master order number  
-tradeOrderItemIdList  
  
| List| True| A collection of trading sub-order numbers  
-trackingNumber  
| String| True| Waybill number  
-shippingServiceCode  
| String| True| Line code  
-carrierCode| String| False| Carrier code (required when using the Seller Shipping route)  
sellerId| Number| True| Seller id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--successPackageInfoList  
  
| List| A collection of results declaring successful shipment  
\---tradeOrderId  
| String| Trading master order number  
\--failPackageInfoList  
| List| A collection of results for declaring failed shipments  
\---tradeOrderId  
| String| Trading master order number  
\---errorCode  
| String| Declaration of shipping failure due to incorrect coding  
\---errorMsg  
| String| Declare the reason for the shipping failure error  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
## 2\. Modify the statement offline and ship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST)

### 2.1. Interface description

  1. Through this interface, you can modify the records of offline declared shipments. You can also change the waybill number and logistics service
  2. Modifications can be made at most twice within 10 natural days
  3. When you use the offline shipping mode for shipping, this interface is a mandatory connection interface



### 2.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.declareship.modify

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
tradeOrderItemIdList  
| List| True| A collection of trading sub-order numbers  
trackingNumber| String| True| Original waybill number  
modifyTrackingNumber| String| True| The modified waybill number  
modifyShippingServiceCode| String| True| The modified line code  
carrierCode| String| False| Carrier code (required when using the Seller Shipping route)  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--tradeOrderId| String| Trading master order number  
\--solutionCode| String| Line code  
\--trackingNumber| String| Waybill number  
\--success| Boolean| Modify the statement to check if the shipment was successful  
\--errorCode| String| Modify the incorrect shipping code in the declaration  
\--errorMsg| String| Modify the reason for the shipping error statement  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
## 3\. Support splitting sub-orders and declaring shipment separately

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0ci9CHVA#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0ci9CHVA#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST)

### 3.1. Interface description

  1. Through this interface, you can declare the shipment of your order
  2. This interface supports splitting sub-orders for shipment
  3. Low through this interface you can order for statement delivery, call this interface, please call aliexpress. Asf. Local. Supply. Shipping. Service. Get interface queries available logistics packaging order lines, Take the line code (shipmentProviderCode) queried from the interface as the input parameter serviceName of this interface



### 3.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.sub.declareship

  1. Parameter



Name| Type| Must| Description  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
subTradeOrderList  
| List<Object>| True| A collection of transaction sub-order information  
-tradeOrderLineId| String| True| Transaction sub-order ID  
-sendType| String| True| Shipping method: All/partPass all: allPartial transmission: part  
-shipmentList| List<Object>| True| Collection of shipping package information  
\--serviceName| String| True| Line code  
\--logisticsNo| String| True| Waybill number  
\--carrierCode| String| False| Carrier code (Required for virtual lines)  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



Name| Type| Description  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--tradeOrderId| String| Trading master order number  
\--subTradeOrderList| List<Object>| A collection of transaction sub-order information  
\---tradeOrderLineId| String| Transaction sub-order ID  
\---sendType| String| Shipping method  
\---shipmentList| List<Object>| Collection of shipping package information  
\----serviceName| String| Line code  
\----logisticsNo| String| Waybill number  
-success| Boolean| Whether the interface call was successful  
-errorCode| String| Error code  
-errorMessage| String| Error message  
  
# Online delivery

### Support the country

The United States, Mexico, Poland, cross-border overseas custody

## 1\. **RTS packaging**

###  Interface description

  1. You can use the platform's logistics routes through this interface to perform online packaging operations, and it supports the selection of quantity for sub-orders for packaging
  2. Only platform logistics route packaging is supported
  3. Low by merchants address query interface (aliexpress. Asf. Local. Supply. Seller. Address. Get), query the delivery available address and return address



### 1.1. Interface input and output parameters

api path: aliexpress.asf.local.supply.split.quantity.rts.pack

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Parameter rules| Description  
---|---|---|---|---|---  
sellerId| String| true| sellerId|   
| Seller Id  
tradeOrderId| Number| true| tradeOrderId|   
| 交易单  
tradeOrderItemSupportItemDTOS| Object[]| true| tradeOrderItemSupportItemDTOS|   
| Sub-order information  
-tradeOrderItemId| Number| true| tradeOrderItemId|   
| Trading sub-order number  
-quantity| Number| true| quantity|   
| Quantity  
addressId| Number| true| addressId|   
| Sender address id  
refundAddressId| String| false| refundAddressId|   
| Return address id  
sendOption| String| false| sendOption|   
|   
Door-to-door collection：DOOR_PICKUPSelf-delivered：SELF_SEND  
  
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

"solutionCode": "AE_XX",

"tradeOrderItemSupportItemDTOS": [

{

"quantity": 1,

"tradeOrderItemId": 8203371802196440

}

]

}

]

  


  1. Response parameter



API parameter name| Parameter type|  Description  
---|---|---  
success| Boolean| Result  
errorCode| String| Error code  
errorMessage| String| Error message  
-data| Object| data  
-trackingNumber| String| Waybill number  
-fulfillmentPackageId| String| Package id  
  
## 2\. RTS declares shipment

### 2.1. **Interface description**

  1. You can perform the shipping operation on the packaged packages in the online shipping mode by calling the shipping rts interface



This interface is a mandatory connection interface

  1. Only platform logistics route packaging is supported
  2. It is optional to declare the shipment of platform delivery packages that have been assigned waybill numbers based on the package id or waybill number



### 2.2. Interface path

aliexpress.asf.local.supply.platform.logistics.rts

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST)

  1. Waybill number



API parameter name| Parameter type| Must| Description  
---|---|---|---  
packageId| String| false| packageId  
tradeOrderId| Number| true| tradeOrderId  
locale| String| true| locale  
trackingNumber| String| false| trackingNumber  
  
  


  1. Response parameter



API parameter name| Parameter type| Sample value| Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--tradeOrderId| Number| tradeOrderId| Trading order id  
\--trackingNumber| String| trackingNumber| Waybill number  
-success| Boolean|  true|  success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 3\. **Query the waybill information**

###  3.1. **Interface description**

  1. Through this interface, you can query the waybill information of the packed orders and print and affix the boxes
  2. This interface is a mandatory connection interface
  3. Only support the printing of parcels for platforms that have already been assigned waybill numbers
  4. You can print the waybill through the fulfillmentPackageId returned by the RTS packaging interface



### 3.2. Interface path

aliexpress.asf.local.supply.platform.logistics.document.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST)

  


  1. Parameter



API parameter name| Parameter type| Must| Sample value|  Description  
---|---|---|---|---  
documentType| String| true| WAY_BILL| This field represents the type of file you need to print, including waybills, picking lists, etc. Please note that currently only waybills (WAY_BILL) are supported for printing.  
fileType| String| false| HTML| This field represents the type of data returned for the file you need to print, currently only supporting PDF format. Therefore, please do not fill in this field for now as it is a reserved field.  
queryDocumentRequestList| Object[]| true| queryDocumentRequestList| queryDocumentRequestList  
-packageId| String| false| packageId| Package id  
-tradeOrderId| Number| true| tradeOrderId| Trading order id  
-trackingNumber| String| false| trackingNumber| Waybill number  
locale| String| true| locale| locale  
  
  


  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--bytes| String| bytes| bytes  
~~\--fileUrl（下线）~~| ~~String~~| ~~fileUrl~~| ~~fileUrl~~  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 4\. **Cancel the package**

###  4.1. **Interface description**

  1. You can cancel the online shipping - packed package by calling this openapi
  2. Only the platform can deliver packages. Once the waybill number is allocated, it cannot be cancelled



### 4.2. Interface path

api path: aliexpress.asf.local.supply.platform.logistics.repack

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST)

  1. Parameter



API parameter name| Parameter type| Must| Sample value|  Description  
---|---|---|---|---  
packageId| String| false| packageId| Package id  
tradeOrderId| Number| true| tradeOrderId| Trading order id  
locale| String| true| es_ES| Language  
trackingNumber| String| false| trackingNumber| Waybill number  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--tradeOrderId| Number| tradeOrderId| 交易单id  
\--trackingNumber| String| trackingNumber| 运单号  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 5\. **Merchant address inquiry**

###  5.1. **Interface description**

  1. Through this interface query you in speed sell tong platform maintenance LanShou address and return address list, will return to addressId LanShou address of this interface as a platform for logistics packaging interface (aliexpress. Asf. Local. Supply. The split. Quantity. The RTS, pack) in use, After invoking the packaging interface, create a logistics order on AliExpress, and the package will be picked up at your door through the collection address you provided.



### 5.2. Interface path

api path: aliexpress.asf.local.supply.seller.address.get

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Parameter rules|  Description  
---|---|---|---|---|---  
addressType| String| true| pickup| Collection address：pickup Return address：refund| Address Type  
locale| String| true| es_ES|   
| locale  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--pickupSellerAddressList| Object[]| pickupSellerAddressList| pickupSellerAddressList  
\---addressId| Number| addressId| addressId  
\---city| String| city| city  
\---country| String| country| country  
\---province| String| province| province  
\---defaultAddress| Boolean| defaultAddress| defaultAddress  
\---memberType| String| memberType| memberType  
\---name| String|  name|  name  
\---phone| String| phone| phone  
\---postCode| String| postCode| postCode  
\---email| String| email| email  
\---streetAddress| String| streetAddress| streetAddress  
\--refundSellerAddressList| Object[]| refundSellerAddressList| refundSellerAddressList  
\---addressId| Number| addressId| addressId  
\---city| String| city| city  
\---country| String| country| country  
\---province| String| province| province  
\---defaultAddress| Boolean| defaultAddress| defaultAddress  
\---memberType| String| memberType| memberType  
\---name| String| name| name  
\---phone| String| phone| phone  
\---postCode| String| postCode| postCode  
\---email| String| email| email  
\---streetAddress| String| streetAddress| streetAddress  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 6\. **Query Package Info**

###  6.1. **Interface description**

  1. Through this interface, you can obtain the tracking numbers, consignor, carrier, and delivery agent information of the packages that are matched and certified on the platform.
  2. If a time is provided, both the start time and the end time must be filled in.
  3. The interface can support the query of up to 90 days of data, and can query a maximum of 50 packages at one time.



### 6.2. Interface path

api path: aliexpress.asf.fulfillment.package.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Description  
---|---|---|---|---  
tradeOrderId| String| false| tradeOrderId| Trade Order Id  
locale| String| false| es_ES| language  
packageId| String| false| packageId| Package Id  
createStartTime| String| false| 1756349803958| Timestamp (13 digits)  
createEndTime| String| false| 1756349803958| Timestamp (13 digits)  
current| String| false| 1| Pages  
pageSize| String| false| 20| Page size（Maximum 50 items per query）  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
data| Object| data| data  
dataSource| Object[]| dataSource| PackageList  
tradeOrderId| String| tradeOrderId| Trade Order Id  
trackingNumber| String| trackingNumber| Mail No  
packageId| String| FP123123123| Package id  
createTime| String| 1756349803958| Package creation time  
waybillAssignFailedReason| String| The failed reason is xxx| Reason for failed assignment of shipping order number  
shippingProviderName| String| AE_XXX| Ship Line Name  
shippingProviderCode| String| AE_XXX| Ship Line Code  
deliveryServiceProvider| String| INPOST| Delivery service provider  
pickupServiceProvider| String| INPOST| Pickup service provider  
status| String| Pending shipment arrangement| Package status  
pageInfo| Object| pageInfo| Page detail  
current| String| 1| PageNum  
pageSize| String| 1| Number of items per page  
total| String| 1| Total Num  
success| Boolean|  true|   
  
errorMessage| String| errorMessage| errorMessage  
errorCode| String| errorCode| errorCode  
  
## 7\. **Unattainable preference setting**

###  7.1. **Interface description**

  1. You can set the preference handling method for unreachable destinations in different countries through this interface: destruction（DESTROY） / return（UNREACHABLE_RETURN）.
  2. When the handling method is to return, the return threshold amount and currency must be transmitted.



### 7.2. Interface path

api path: aliexpress.asf.local.unreachable.preference.update

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)

  1. Parameter



**API parameter name**| **Parameter type**| **Must**| **Description**  
---|---|---|---  
countryCode| String| true| Country Code  
locale| String| false| Locale  
dealType| String| true| Handling method (DESTROY / UNREACHABLE_RETURN)  
returnAmount| String| false| Return threshold amount, processing method = Return mandatory fields  
returnAmountCurrency| String| false| Return threshold amount currency，processing method = Return mandatory fields  
  
  1. Response parameter



**API parameter name**| **Parameter type**| **Description**  
---|---|---  
result| Object| result  
success| String| success  
errorMessage| String| Error Message  
errorCode| String| Error Code  
data| String| data  
  
## 8\. **Unattainable preference query**

###  8.1. **Interface description**

  1. You can use this interface to query the handling methods for unreachable preferences set by the current merchant.
  2. If no country code is provided, it will return all the handling methods set by the current merchant.



### 8.2. Interface path

api path: aliexpress.asf.local.unreachable.preference.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)

  1. Parameter



**API parameter name**| **Parameter type**| **Must**| **Description**  
---|---|---|---  
countryCode| String| false| Country Code  
locale| String| false| Locale  
  
  1. Response parameter



**API parameter name**| **Parameter type**| **Description**  
---|---|---  
result| Object| result  
data| Object[]| data  
dealType| String| Handling method (DESTROY / UNREACHABLE_RETURN)  
returnAmount| String| Return threshold amount  
returnAmountCurrency| String| Return threshold amount currency  
countryCode| String| Country Code  
success| String| success  
errorMessage| String| Error Message  
errorCode| String| Error Code

---

## 中文原文

# 一、Business background and value

To further enhance the shopping experience of consumers and meet the diverse demands of merchants in their operations on AliExpress, the overseas hosting project has now launched a full-scale recruitment drive. Against this backdrop, it is necessary for ISV partners to actively participate in the development of relevant functions to ensure that merchants can smoothly carry out overseas hosting business.

# 二、Shipping operation process

### Offline declaration of shipment：

### **![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1758771300884-f3d0af4e-f20a-4aee-af3f-672a17d96176.jpeg)**Online declaration of shipment：

# **![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/99856786/1763625669729-d1719a56-c97a-4cdc-ae58-6d359fa218a9.jpeg)**三、API-related

##  1\. The shipping route can be checked

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)

### 1.1. Interface description

  1. Through this interface, the available shipping routes for a certain order can be queried. When a merchant needs to package a certain order, they can pass in the main transaction order and the corresponding sub-transaction order list, and the interface will return the list of available shipping routes for this order
  2. This interface is a mandatory access interface
  3. The available line type is deliveryMode = DBS/ONLINE. When it returns that DBS only supports offline shipping and the ONLINE type line only supports online shipping mode, an online shipping interface needs to be used



### 1.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.shipping.service.get

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
tradeOrderItemIdList  
| List| True| A collection of trading sub-order numbers  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--shipmentProviderDTOList  
| List| shipmentProviderDTOList  
\---shipmentProviderName| String| Line name  
\---shipmentProviderCode| String| Line code  
\---deliveryMode| String| Line type  
\---carrierInfoDTOList| List| List of carriers  
\----carrierName| String| Name of the carrier  
\----carrierCode| String| Carrier code  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
# Offline delivery

## 1\. Offline bulk declaration of shipment

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST)

### 1.1. Interface description

  1. Low through this interface you can order for statement delivery, call this interface, please call aliexpress. Asf. Local. Supply. Shipping. Service. Get interface queries available logistics packaging order lines, Take the line code (shipmentProviderCode) queried from the interface as the input parameter shippingServiceCode of this interface
  2. When you use the offline shipping mode for shipping, this interface is a mandatory connection interface



### 1.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.batch.declareship

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
declareShipOpenRequestList  
| List| True| declareShipOpenRequestList  
-tradeOrderId  
  
| Number| True| Trading master order number  
-tradeOrderItemIdList  
  
| List| True| A collection of trading sub-order numbers  
-trackingNumber  
| String| True| Waybill number  
-shippingServiceCode  
| String| True| Line code  
-carrierCode| String| False| Carrier code (required when using the Seller Shipping route)  
sellerId| Number| True| Seller id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--successPackageInfoList  
  
| List| A collection of results declaring successful shipment  
\---tradeOrderId  
| String| Trading master order number  
\--failPackageInfoList  
| List| A collection of results for declaring failed shipments  
\---tradeOrderId  
| String| Trading master order number  
\---errorCode  
| String| Declaration of shipping failure due to incorrect coding  
\---errorMsg  
| String| Declare the reason for the shipping failure error  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
## 2\. Modify the statement offline and ship

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST)

### 2.1. Interface description

  1. Through this interface, you can modify the records of offline declared shipments. You can also change the waybill number and logistics service
  2. Modifications can be made at most twice within 10 natural days
  3. When you use the offline shipping mode for shipping, this interface is a mandatory connection interface



### 2.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.declareship.modify

  1. Parameter



**Name**| **Type**| **Must**| **Description**  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
tradeOrderItemIdList  
| List| True| A collection of trading sub-order numbers  
trackingNumber| String| True| Original waybill number  
modifyTrackingNumber| String| True| The modified waybill number  
modifyShippingServiceCode| String| True| The modified line code  
carrierCode| String| False| Carrier code (required when using the Seller Shipping route)  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



**Name**| **Type**| **Description**  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--tradeOrderId| String| Trading master order number  
\--solutionCode| String| Line code  
\--trackingNumber| String| Waybill number  
\--success| Boolean| Modify the statement to check if the shipment was successful  
\--errorCode| String| Modify the incorrect shipping code in the declaration  
\--errorMsg| String| Modify the reason for the shipping error statement  
-success| Boolean| Whether the interface call was successful  
-error_code| String| Error code  
-error_message| String| Error message  
  
## 3\. Support splitting sub-orders and declaring shipment separately

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0ci9CHVA#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0ci9CHVA#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST)

### 3.1. Interface description

  1. Through this interface, you can declare the shipment of your order
  2. This interface supports splitting sub-orders for shipment
  3. Low through this interface you can order for statement delivery, call this interface, please call aliexpress. Asf. Local. Supply. Shipping. Service. Get interface queries available logistics packaging order lines, Take the line code (shipmentProviderCode) queried from the interface as the input parameter serviceName of this interface



### 3.2. Interface input and output parameters

api path: aliexpress.asf.local.supply.sub.declareship

  1. Parameter



Name| Type| Must| Description  
---|---|---|---  
tradeOrderId  
| Number| True| Transaction order number  
subTradeOrderList  
| List<Object>| True| A collection of transaction sub-order information  
-tradeOrderLineId| String| True| Transaction sub-order ID  
-sendType| String| True| Shipping method: All/partPass all: allPartial transmission: part  
-shipmentList| List<Object>| True| Collection of shipping package information  
\--serviceName| String| True| Line code  
\--logisticsNo| String| True| Waybill number  
\--carrierCode| String| False| Carrier code (Required for virtual lines)  
sellerId  
| Number| True| Seller Id  
  
  1. Response parameter



Name| Type| Description  
---|---|---  
openApiResponseDTO| Object| OpenApiResponseDTO  
-data| Object| data  
\--tradeOrderId| String| Trading master order number  
\--subTradeOrderList| List<Object>| A collection of transaction sub-order information  
\---tradeOrderLineId| String| Transaction sub-order ID  
\---sendType| String| Shipping method  
\---shipmentList| List<Object>| Collection of shipping package information  
\----serviceName| String| Line code  
\----logisticsNo| String| Waybill number  
-success| Boolean| Whether the interface call was successful  
-errorCode| String| Error code  
-errorMessage| String| Error message  
  
# Online delivery

### Support the country

The United States, Mexico, Poland, cross-border overseas custody

## 1\. **RTS packaging**

###  Interface description

  1. You can use the platform's logistics routes through this interface to perform online packaging operations, and it supports the selection of quantity for sub-orders for packaging
  2. Only platform logistics route packaging is supported
  3. Low by merchants address query interface (aliexpress. Asf. Local. Supply. Seller. Address. Get), query the delivery available address and return address



### 1.1. Interface input and output parameters

api path: aliexpress.asf.local.supply.split.quantity.rts.pack

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Parameter rules| Description  
---|---|---|---|---|---  
sellerId| String| true| sellerId|   
| Seller Id  
tradeOrderId| Number| true| tradeOrderId|   
| 交易单  
tradeOrderItemSupportItemDTOS| Object[]| true| tradeOrderItemSupportItemDTOS|   
| Sub-order information  
-tradeOrderItemId| Number| true| tradeOrderItemId|   
| Trading sub-order number  
-quantity| Number| true| quantity|   
| Quantity  
addressId| Number| true| addressId|   
| Sender address id  
refundAddressId| String| false| refundAddressId|   
| Return address id  
sendOption| String| false| sendOption|   
|   
Door-to-door collection：DOOR_PICKUPSelf-delivered：SELF_SEND  
  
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

"solutionCode": "AE_XX",

"tradeOrderItemSupportItemDTOS": [

{

"quantity": 1,

"tradeOrderItemId": 8203371802196440

}

]

}

]

  


  1. Response parameter



API parameter name| Parameter type|  Description  
---|---|---  
success| Boolean| Result  
errorCode| String| Error code  
errorMessage| String| Error message  
-data| Object| data  
-trackingNumber| String| Waybill number  
-fulfillmentPackageId| String| Package id  
  
## 2\. RTS declares shipment

### 2.1. **Interface description**

  1. You can perform the shipping operation on the packaged packages in the online shipping mode by calling the shipping rts interface



This interface is a mandatory connection interface

  1. Only platform logistics route packaging is supported
  2. It is optional to declare the shipment of platform delivery packages that have been assigned waybill numbers based on the package id or waybill number



### 2.2. Interface path

aliexpress.asf.local.supply.platform.logistics.rts

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST)

  1. Waybill number



API parameter name| Parameter type| Must| Description  
---|---|---|---  
packageId| String| false| packageId  
tradeOrderId| Number| true| tradeOrderId  
locale| String| true| locale  
trackingNumber| String| false| trackingNumber  
  
  


  1. Response parameter



API parameter name| Parameter type| Sample value| Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--tradeOrderId| Number| tradeOrderId| Trading order id  
\--trackingNumber| String| trackingNumber| Waybill number  
-success| Boolean|  true|  success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 3\. **Query the waybill information**

###  3.1. **Interface description**

  1. Through this interface, you can query the waybill information of the packed orders and print and affix the boxes
  2. This interface is a mandatory connection interface
  3. Only support the printing of parcels for platforms that have already been assigned waybill numbers
  4. You can print the waybill through the fulfillmentPackageId returned by the RTS packaging interface



### 3.2. Interface path

aliexpress.asf.local.supply.platform.logistics.document.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST)

  


  1. Parameter



API parameter name| Parameter type| Must| Sample value|  Description  
---|---|---|---|---  
documentType| String| true| WAY_BILL| This field represents the type of file you need to print, including waybills, picking lists, etc. Please note that currently only waybills (WAY_BILL) are supported for printing.  
fileType| String| false| HTML| This field represents the type of data returned for the file you need to print, currently only supporting PDF format. Therefore, please do not fill in this field for now as it is a reserved field.  
queryDocumentRequestList| Object[]| true| queryDocumentRequestList| queryDocumentRequestList  
-packageId| String| false| packageId| Package id  
-tradeOrderId| Number| true| tradeOrderId| Trading order id  
-trackingNumber| String| false| trackingNumber| Waybill number  
locale| String| true| locale| locale  
  
  


  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--bytes| String| bytes| bytes  
~~\--fileUrl（下线）~~| ~~String~~| ~~fileUrl~~| ~~fileUrl~~  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 4\. **Cancel the package**

###  4.1. **Interface description**

  1. You can cancel the online shipping - packed package by calling this openapi
  2. Only the platform can deliver packages. Once the waybill number is allocated, it cannot be cancelled



### 4.2. Interface path

api path: aliexpress.asf.local.supply.platform.logistics.repack

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST)

  1. Parameter



API parameter name| Parameter type| Must| Sample value|  Description  
---|---|---|---|---  
packageId| String| false| packageId| Package id  
tradeOrderId| Number| true| tradeOrderId| Trading order id  
locale| String| true| es_ES| Language  
trackingNumber| String| false| trackingNumber| Waybill number  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--tradeOrderId| Number| tradeOrderId| 交易单id  
\--trackingNumber| String| trackingNumber| 运单号  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 5\. **Merchant address inquiry**

###  5.1. **Interface description**

  1. Through this interface query you in speed sell tong platform maintenance LanShou address and return address list, will return to addressId LanShou address of this interface as a platform for logistics packaging interface (aliexpress. Asf. Local. Supply. The split. Quantity. The RTS, pack) in use, After invoking the packaging interface, create a logistics order on AliExpress, and the package will be picked up at your door through the collection address you provided.



### 5.2. Interface path

api path: aliexpress.asf.local.supply.seller.address.get

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Parameter rules|  Description  
---|---|---|---|---|---  
addressType| String| true| pickup| Collection address：pickup Return address：refund| Address Type  
locale| String| true| es_ES|   
| locale  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
-data| Object| data| data  
\--pickupSellerAddressList| Object[]| pickupSellerAddressList| pickupSellerAddressList  
\---addressId| Number| addressId| addressId  
\---city| String| city| city  
\---country| String| country| country  
\---province| String| province| province  
\---defaultAddress| Boolean| defaultAddress| defaultAddress  
\---memberType| String| memberType| memberType  
\---name| String|  name|  name  
\---phone| String| phone| phone  
\---postCode| String| postCode| postCode  
\---email| String| email| email  
\---streetAddress| String| streetAddress| streetAddress  
\--refundSellerAddressList| Object[]| refundSellerAddressList| refundSellerAddressList  
\---addressId| Number| addressId| addressId  
\---city| String| city| city  
\---country| String| country| country  
\---province| String| province| province  
\---defaultAddress| Boolean| defaultAddress| defaultAddress  
\---memberType| String| memberType| memberType  
\---name| String| name| name  
\---phone| String| phone| phone  
\---postCode| String| postCode| postCode  
\---email| String| email| email  
\---streetAddress| String| streetAddress| streetAddress  
-success| Boolean| success| success  
-errorMessage| String| errorMessage| errorMessage  
-errorCode| String| errorCode| errorCode  
  
## 6\. **Query Package Info**

###  6.1. **Interface description**

  1. Through this interface, you can obtain the tracking numbers, consignor, carrier, and delivery agent information of the packages that are matched and certified on the platform.
  2. If a time is provided, both the start time and the end time must be filled in.
  3. The interface can support the query of up to 90 days of data, and can query a maximum of 50 packages at one time.



### 6.2. Interface path

api path: aliexpress.asf.fulfillment.package.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)

  1. Parameter



API parameter name| Parameter type| Must| Sample value| Description  
---|---|---|---|---  
tradeOrderId| String| false| tradeOrderId| Trade Order Id  
locale| String| false| es_ES| language  
packageId| String| false| packageId| Package Id  
createStartTime| String| false| 1756349803958| Timestamp (13 digits)  
createEndTime| String| false| 1756349803958| Timestamp (13 digits)  
current| String| false| 1| Pages  
pageSize| String| false| 20| Page size（Maximum 50 items per query）  
  
  1. Response parameter



API parameter name| Parameter type| Sample value|  Description  
---|---|---|---  
result| Object| result| result  
data| Object| data| data  
dataSource| Object[]| dataSource| PackageList  
tradeOrderId| String| tradeOrderId| Trade Order Id  
trackingNumber| String| trackingNumber| Mail No  
packageId| String| FP123123123| Package id  
createTime| String| 1756349803958| Package creation time  
waybillAssignFailedReason| String| The failed reason is xxx| Reason for failed assignment of shipping order number  
shippingProviderName| String| AE_XXX| Ship Line Name  
shippingProviderCode| String| AE_XXX| Ship Line Code  
deliveryServiceProvider| String| INPOST| Delivery service provider  
pickupServiceProvider| String| INPOST| Pickup service provider  
status| String| Pending shipment arrangement| Package status  
pageInfo| Object| pageInfo| Page detail  
current| String| 1| PageNum  
pageSize| String| 1| Number of items per page  
total| String| 1| Total Num  
success| Boolean|  true|   
  
errorMessage| String| errorMessage| errorMessage  
errorCode| String| errorCode| errorCode  
  
## 7\. **Unattainable preference setting**

###  7.1. **Interface description**

  1. You can set the preference handling method for unreachable destinations in different countries through this interface: destruction（DESTROY） / return（UNREACHABLE_RETURN）.
  2. When the handling method is to return, the return threshold amount and currency must be transmitted.



### 7.2. Interface path

api path: aliexpress.asf.local.unreachable.preference.update

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)

  1. Parameter



**API parameter name**| **Parameter type**| **Must**| **Description**  
---|---|---|---  
countryCode| String| true| Country Code  
locale| String| false| Locale  
dealType| String| true| Handling method (DESTROY / UNREACHABLE_RETURN)  
returnAmount| String| false| Return threshold amount, processing method = Return mandatory fields  
returnAmountCurrency| String| false| Return threshold amount currency，processing method = Return mandatory fields  
  
  1. Response parameter



**API parameter name**| **Parameter type**| **Description**  
---|---|---  
result| Object| result  
success| String| success  
errorMessage| String| Error Message  
errorCode| String| Error Code  
data| String| data  
  
## 8\. **Unattainable preference query**

###  8.1. **Interface description**

  1. You can use this interface to query the handling methods for unreachable preferences set by the current merchant.
  2. If no country code is provided, it will return all the handling methods set by the current merchant.



### 8.2. Interface path

api path: aliexpress.asf.local.unreachable.preference.query

[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)

  1. Parameter



**API parameter name**| **Parameter type**| **Must**| **Description**  
---|---|---|---  
countryCode| String| false| Country Code  
locale| String| false| Locale  
  
  1. Response parameter



**API parameter name**| **Parameter type**| **Description**  
---|---|---  
result| Object| result  
data| Object[]| data  
dealType| String| Handling method (DESTROY / UNREACHABLE_RETURN)  
returnAmount| String| Return threshold amount  
returnAmountCurrency| String| Return threshold amount currency  
countryCode| String| Country Code  
success| String| success  
errorMessage| String| Error Message  
errorCode| String| Error Code
