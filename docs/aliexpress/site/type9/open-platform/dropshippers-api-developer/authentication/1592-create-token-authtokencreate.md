# Create token /auth/token/create

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1592
- **Section**: Open Platform / DropShippers API Developer / Authentication
- **docId**: 1592
- **Author**: WB01227502
- **Last modified**: 2024-04-11 18:20:41
- **Views**: 10211

---

# Create token

  


After the user authorizes, they will be redirected to the redirect_uri (callback URL) set by the developer in Step 1, along with the temporary token code. The app then uses the code to exchange for an access_token from the open platform backend interface. This interface must be submitted using the POST method and the https protocol.

  


## JAVA Demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public class MainClass {

public static void main(String[] args) {

String url = "https://api-sg.aliexpress.com";

String appkey = "your_appkey";

String appSecret = "your_appSecret";

String action = "/auth/token/create";

  


IopClient client = new IopClientImpl(url, appkey, appSecret);

IopRequest request = new IopRequest();

request.setApiName(action);

request.addApiParameter("code", "your_code");

  


try {

IopResponse response = client.execute(request, Protocol.GOP);

  


System.out.println(JSON.toJSON(response));

System.out.println(response.getGopResponseBody());

  


} catch (Exception e) {

e.printStackTrace();

}

}

}

## PHP Demo

  


**！ATTENTION！：**

For system-level API requests (such as those in PHP), a different URL is required, which should be used as follows.

`<https://api-sg.aliexpress.com/rest>`

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

<?php

  


$url = "https://api-sg.aliexpress.com/rest";

// For system-level request addresses, you need to use the above URL

$appkey = "your_appkey";

$appSecret = "your_appSecret";

$action = "/auth/token/create";

  


$client = new IopClientImpl($url, $appkey, $appSecret);

$request = new IopRequest();

$request->setApiName($action);

$request->addApiParameter("code", "your_code");

  


try {

$response = $client->execute($request, Protocol::GOP);

echo json_encode($response);

echo $response->getGopResponseBody();

} catch (Exception $e) {

echo $e->getMessage();

## Request

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"refresh_token_valid_time": "1500",

"havana_id": "10000",

"code": "0",

"expire_time": "1500",

"locale": "zh_CN",

"user_nick": "cn1001",

"access_token": "50000601c30atpedfgu3LVvik87Ixlsvle3mSoB7701ceb156fPunYZ43GBg",

"refresh_token": "500016000300bwa2WteaQyfwBMnPxurcA0mXGhQdTt18356663CfcDTYpWoi",

"account_id": "7063844",

"user_id": "10101",

"account_platform": "seller_center",

"refresh_expires_in": "60",

"expires_in": "10",

"sp": "global",

"request_id": "0ba2887315178178017221014",

"seller_id": "1001",

"account": "xxx@126.com"

}

## The captured return field explanation

gopErrorCode| Error code for the API call, "0" usually indicates no error, call successful| "0"  
---|---|---  
gopRequestId| Unique identifier for the API request, used for tracking and debugging| "2141244f17116066265025345"  
gopResponseBody| Body content of the API response| "{"refresh_token_valid_time":1711779426000, ...}"  
success| Whether the API call was successful| TRUE  
refresh_token_valid_time| Timestamp for the validity of the refresh token, in milliseconds| "1711779426000"  
havana_id| User's Havana ID| "3000021188814"  
expire_time| Expiry timestamp for the access token, in milliseconds. Used to prompt the user about the expiration time of the accessToken.| "1711693026000"  
locale| Language| "zh_CN"  
user_nick| User's nickname| "kr1040495815atrae"  
access_token| Access token, used for authentication in API calls|   
  
refresh_token| Refresh token, used to obtain a new access token after the current one expires|   
  
user_id| User's ID|   
  
account_platform|   
| "buyerApp"  
refresh_expires_in| Remaining validity time for the refresh token (seconds)| 172800 - app status is test  
expires_in| Remaining validity time for the access token (seconds)| 86400 - app status is test

---

## 中文原文

CreatToken
