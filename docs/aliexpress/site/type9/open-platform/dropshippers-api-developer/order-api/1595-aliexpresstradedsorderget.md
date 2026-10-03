# aliexpress.trade.ds.order.get

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1595
- **Section**: Open Platform / DropShippers API Developer / Order API
- **docId**: 1595
- **Author**: WB01227502
- **Last modified**: 2025-02-27 15:03:55
- **Views**: 6719

---

# API

`GET/POST：``**aliexpress.trade.ds.order.get**`

**Description: Used to query AliExpress orders under the corresponding account.**

#  Request Parameter

Name| Type| Required or not| Description  
---|---|---|---  
**◉****single_order_query**| **Object[]**| **Yes**| **Order query conditions**  
order_id| Number| Yes| Your AliExpress order id.()  
  
# Response Struct

Name| Type| Description  
---|---|---  
**◉****result**| **Object**| **order information**  
**◎****user_order_amount**| **List[Object]**| **Order amount in user's pay currency**  
pay_timeout_second| String| Seconds for pay expiration, from order created  
order_paidtime_string| String| Order paid time  
gmt_create| String| Order creation time  
order_status| String| Order status  
logistics_status| String| Logistics status  
amount| String| Amount  
currency_code| String| Currency  
**◎****order_amount**| **List[Object]**| **Order amount**  
amount| String| Amount  
currency_code| String| Currency code  
**◎****child_order_list**| **List[Object]**| **Child order list**  
**○****actual_tax_fee**| **List[Object]**| **TAX amount in user's pay currency**  
amount| String| Amount  
currency_code| String| Currency  
**○****actual_shipping_fee**| **List[Object]**| **Actual shipping fee = shippingfee - shippingdiscount**  
amount| String| Fee amount   
currency_code| String| Currency  
already_include_tax| String| Does the product fee already include tax  
**○****shipping_fee**| **List[Object]**| **Shipping fee**  
amount| String| Amount  
currency_code| String| Currency  
**○****sale_discount_fee**| **List[Object]**| **Sale discount**  
amount| String| Amount  
currency_code| String| Currency  
**○****sale_fee**| **List[Object]**| **sale fee**  
amount| String| Amount  
currency_code| String| Currency  
**○****actual_fee**| **List[Object]**| **Actual fee = sale fee - sale discount + actual shipping**  
amount| String| Amount  
currency_code| String| Currency  
**○****shipping_discount_fee**| **List[Object]**| **Shipping discount**  
amount| String| Amount  
currency_code| String| Currency  
end_reason| String| Order's end reason CANCELED  
sku_id| String| SKU id  
product_id| Number| Product id  
**○****product_price**| **List[Object]**| **Product price**  
amount| String| Amount  
currency_code| String| Currency code  
product_name| String| Product name  
product_count| Number| Number of products  
**◎****logistics_info_list**| **List[Object]**| **Order logistics information list**  
logistics_no| String| Logistics tracking number**(****No more maintenance, expected to be offline.****You can query the order logistics track through[aliexpress.ds.order.tracking.get](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1660) API.****)**  
logistics_service| String| Logistics service name**(****No more maintenance, expected to be offline.****You can query the order logistics track through[aliexpress.ds.order.tracking.get](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1660) API.****)**  
**◎****store_info**| **List[Object]**| **store Information**  
store_id| Number| Store id  
store_name| String| Store name  
store_url| String| Store URL  
  
# ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_截屏2025-02-27 14.58.42_1740639562692__SLVL.png)

# Response

## Successful response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_trade_ds_order_get_response": {

"result": {

"gmt_create": "2024-09-09 21:00:03",

"order_status": "FINISH",

"logistics_info_list": {

"aeop_order_logistics_info": [

{

"logistics_service": "CAINIAO_FULFILLMENT_STD",

"logistics_no": "LP00675700340000"

}

]

},

"store_info": {

"store_id": 1103800006,

"store_name": "Kedi Bottles Store"

},

"user_order_amount": {

"amount": "8.34",

"currency_code": "USD"

},

"child_order_list": {

"aeop_child_order_info": [

{

"product_count": 1,

"sku_id": "1200003702000037",

"product_name": "500ML Insulated Water Bottle",

"shipping_fee": {

"amount": "0.93",

"currency_code": "USD"

},

"actual_fee": {

"amount": "8.12",

"currency_code": "USD"

}

}

]

},

"logistics_status": "BUYER_ACCEPT_GOODS"

},

"request_id": "2102e76417290680900002444"

}

}

## Faild response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"error_response": {

"code": "15",

"type": "ISP",

"sub_code": "isv.insufficient-permission",

"sub_msg": "Insufficient permission.",

"msg": "Remote service error",

"request_id": "210126da17406391015547789"

}

}

#   


  


# ERROR CODE

  


# Common Issues

## Q:Why did I query immediately after the order was created and the result was failed?

**A:** After the order is created, it needs to be synchronized to the server in the region, so it usually takes a few seconds. You can query it 10 seconds after creating the order.

  


# Status

## "order_status" enumeration

  


**Sstus**| **CODE**  
---|---  
Order placed successfully| PLACE_ORDER_SUCCESS  
Payment processing| PAYMENT_PROCESSING  
Waiting for seller to confirm amount| WAIT_SELLER_EXAMINE_MONEY  
Risk control in progress| RISK_CONTROL  
Ongoing risk control| RISK_CONTROL_HOLD  
Waiting for seller to ship| WAIT_SELLER_SEND_GOODS  
Partial shipment| SELLER_PART_SEND_GOODS  
Waiting for buyer to receive goods| WAIT_BUYER_ACCEPT_GOODS  
Order completed (confirm receipt/close order)| FINISH  
Cancel order| IN_CANCEL  
Waiting for group formation| WAIT_GROUP  
Waiting to supplement shipping address| WAIT_COMPLETE_ADDRESS  
  
## "logistics_status" enumeration

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

DEFAULT,

WAIT_SELLER_SEND_GOODS,

SELLER_SEND_PART_GOODS,

SELLER_SEND_GOODS,

BUYER_ACCEPT_GOODS,

NO_LOGISTICS;

  


# Demo code

## Java Demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

String url = "https://api-sg.aliexpress.com";

String appkey = "your_appkey";

String appSecret = "your_appSecret";

  


IopClient client = new IopClient(url, appkey, appSecret);

IopRequest request = new IopRequest();

  


request.setApiName("aliexpress.trade.ds.order.get");

request.addApiParameter("single_order_query", "{\"order_id\":\"10000001\"}");

  


IopResponse response = client.execute(request, accessToken, Protocol.TOP);

  


System.out.println(response.getBody());

## PHP Demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

<?php

  


$url = "https://api-sg.aliexpress.com/sync";

//The request address for system-level APIs (such as php) is different, and you need to use the URL below.

$appkey = "Your-appkey";

  


$appSecret = "Your-appSecret";

$accessToken = "Your-accessToken";

  


$c = new IopClient($url, $appkey, $appSecret);

  


$request = new IopRequest('aliexpress.trade.ds.order.get');

$request->addApiParam('single_order_query','{\"order_id\":\"10000001\"}');

  


var_dump($c->execute($request, $accessToken));

#   


# [ChangeLog](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1669)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

---

## 中文原文

aliexpress.trade.ds.order.get
