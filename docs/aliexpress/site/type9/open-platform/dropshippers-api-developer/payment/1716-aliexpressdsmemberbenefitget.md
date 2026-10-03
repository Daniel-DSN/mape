# aliexpress.ds.member.benefit.get

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1716
- **Section**: Open Platform / DropShippers API Developer / Payment
- **docId**: 1716
- **Author**: WB01227502
- **Last modified**: 2025-03-10 10:07:48
- **Views**: 4120

---

## API

`GET/POST:``aliexpress.ds.member.benegit.get`

**Description：The API for querying member benefit detail.**

  


#  Request Parameter

Name| Type| Required or not| Description  
---|---|---|---  
  
# Response Struct

**Name**| **Type**| **Description**  
---|---|---  
rsp_msg| String| Rsp_msg  
rsp_code| String| Rsp_code  
**◉****result**| **Object[]**| **Result**  
code| String| Benefit code  
title| String| Benefit title  
canApply| String| Flag if can apply the benefit  
canBenefit| String| Flag if already own the benefit  
  
# Response

## Successful response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ds_member_benefit_get": {

"result": [

{

"canApply": "true",

"code": "auto-pay",

"title": "auto-pay",

"canBenefit": "true"

}

],

"code": "0",

"rsp_code": "rsp_code",

"rsp_msg": "rsp_msg",

"request_id": "0ba2887315178178017221014"

}

}

## Faild response

# Demo code

## Java demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

String url = "https://api-sg.aliexpress.com";

String appkey = "your_appkey";

String appSecret = "your_appSecret";

  


request.setApiName("aliexpress.ds.member.benefit.get");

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

$request = new IopRequest('aliexpress.ds.member.benefit.get');

var_dump($c->execute($request, $accessToken));

  


  


# [ChangeLog](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1669)

---

## 中文原文

## API

`GET/POST:``aliexpress.ds.member.benegit.get`

**Description：The API for querying member benefit detail.**

  


#  Request Parameter

Name| Type| Required or not| Description  
---|---|---|---  
  
# Response Struct

**Name**| **Type**| **Description**  
---|---|---  
rsp_msg| String| Rsp_msg  
rsp_code| String| Rsp_code  
**◉****result**| **Object[]**| **Result**  
code| String| Benefit code  
title| String| Benefit title  
canApply| String| Flag if can apply the benefit  
canBenefit| String| Flag if already own the benefit  
  
# Response

## Successful response

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ds_member_benefit_get": {

"result": [

{

"canApply": "true",

"code": "auto-pay",

"title": "auto-pay",

"canBenefit": "true"

}

],

"code": "0",

"rsp_code": "rsp_code",

"rsp_msg": "rsp_msg",

"request_id": "0ba2887315178178017221014"

}

}

## Faild response

# Demo code

## Java demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

String url = "https://api-sg.aliexpress.com";

String appkey = "your_appkey";

String appSecret = "your_appSecret";

  


  


request.setApiName("aliexpress.ds.member.benefit.get");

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

$request = new IopRequest('aliexpress.ds.member.benefit.get');

var_dump($c->execute($request, $accessToken));

  


# ERROR CODE

  


# Common errors

  


# [ChangeLog](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.456459b2MAmd59&nodeId=27493&docId=118729#/?docId=1669)
