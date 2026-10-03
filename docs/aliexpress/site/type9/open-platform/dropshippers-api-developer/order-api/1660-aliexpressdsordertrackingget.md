# aliexpress.ds.order.tracking.get

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1660
- **Section**: Open Platform / DropShippers API Developer / Order API
- **docId**: 1660
- **Author**: WB01227502
- **Last modified**: 2025-03-10 10:34:25
- **Views**: 5156

---

## API

`GET/POST:``aliexpress.ds.order.tracking.get`

**Description：Get DropShip Order Tracking info.**

  


#  Request Parameter

Name| Type| Required or not| Description  
---|---|---|---  
ae_order_id| String| Yes| Order ID which you get from aliexpress.ds.order.create  
language| String| Yes| Language  
  
# Response Struct

Name| Type| Description  
---|---|---  
**◉****result**| **Object**| **result**  
ret| Boolean| true for success  
code| String| error code  
**◎****data**| **Object**| **tracking list dto**  
**○****tracking_detail_line_list**| **Object[]**| **tracking list**  
mail_no| String| mail number  
**◎****detail_node_list**| **Object[]**| **tracking node**  
tracking_name| String| tracking node description  
time_stamp| Number| timestamp  
tracking_detail_desc| String| tracking node description  
carrier_name| String| carrier name  
eta_time_stamps| Number| timestamp  
**◎****package_item_list**| **Object[]**| **package item**  
item_id| Number| item id  
quantity| Number| count  
item_title| String| item title  
sku_desc| String| sku desc  
msg| String| error message  
  
# Response

## Successful response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ds_order_tracking_get_response": {

"result": {

"ret": true,

"msg": "",

"code": "",

"data": {

"tracking_detail_line_list": {

"tracking_detail": [

{

"detail_node_list": {

"detail_node": [

{

"time_stamp": 1739928180000,

"tracking_detail_desc": "Your package arrived at local Facility.",

"tracking_name": "Delivery update"

}

]

},

"package_item_list": {

"package_item": [

{

"sku_desc": "Color:Silvery; Size:M",

"quantity": 1,

"item_id": 1005008453688391,

"item_title": "Elegant Flounce Mini Skirts Suits Women..."

}

]

},

"carrier_name": "AliExpress standard shipping",

"mail_no": "4209795192144903600008220012159992",

"eta_time_stamps": 1740273780000

}

]

}

}

},

"request_id": "21411e5617409909645296164"

}

}

## Faild response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ds_order_tracking_get_response": {

"result": {

"ret": false,

"msg": "TRACKING DATA NOT FOUND",

"code": "1001"

},

"request_id": "2101243217409925448971244"

}

}

# Demo code

## Java demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

String url = "https://api-sg.aliexpress.com";

String appkey = "your_appkey";

String appSecret = "your_appSecret";

  


request.setApiName("aliexpress.ds.order.tracking.get");

request.addApiParameter("ae_order_id", "12345");

request.addApiParameter("language", "en_US");

IopResponse response = client.execute(request, accessToken, Protocol.TOP);

System.out.println(response.getBody());

## PHP demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

<?php

$url = "https://api-sg.aliexpress.com/sync";

//The request address for system-level APIs (such as php) is different, and you need to use the URL below.

$appkey = "Your-appkey";

$appSecret = "Your-appSecret";

$accessToken = "Your-accessToken";

  


$c = new IopClient(url,appkey,appSecret);

$request = new IopRequest('aliexpress.ds.order.tracking.get');

$request->addApiParam('ae_order_id','12345');

$request->addApiParam('language','en_US');

var_dump($c->execute($request, $accessToken));

  


  


# [ChangeLog](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1669)
