# Seller authorization introduction

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1364
- **Section**: Open Platform / Overseas Developers / Developer's Guide / Seller Authorization
- **docId**: 1364
- **Author**: WB01077531
- **Last modified**: 2024-03-29 15:39:35
- **Views**: 21899

---

If your application needs to access the business data of Aliexpress sellers (like product and order information) through Aliexpress Open Platform, you need to get the authorization from sellers, that is, the “Access Token” required for accessing the sellers’ data. You need to guide the sellers to complete the flow of “using Aliexpress seller account to log in and authorize the application”. This process uses the international OAuth2.0 standard protocol for user authentication and authorization.

Aliexpress Open Platform adopts the “Code for token” mode, described as follows.

## **Service address**

## ![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1649404241437-f0981897-dc69-464b-8643-11c4381c3eb7.png)**Authorization steps**

The figure below shows the authorization steps:

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1643096565942-d2dd4106-af70-4b3f-955c-c9700290bd68.png)

### **1\. Concatenate authorization URL**

**Sample link for authorization:**

https://api-sg.aliexpress.com/oauth/authorize?response_type=code&force_auth=true&redirect_uri=${app call back url}&client_id=${appkey}

Note that the “client_id” and “redirect_uri” should be replaced with the ones of your own application.

The following table lists the parameters and their description.

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1689824047095-f9b44d58-fecd-41d6-b6b4-e47e2a331067.png)

### **2\. Guide sellers to authorize**

Guide a seller to open the above authorization URL through the web browser. The following window with the login panel is displayed. The permissions to be granted to the application after the authorization are listed on the left. The seller selects the country, enters seller account and password, and clicks the “Sign in And Authorize” button to complete the authorization of the application.

**Note** :

Take the following steps to complete the authorization:

1\. Authorize using the seller account and password for the MY site.

2\. Use the code returned to the callback URL to get the access token.

See the screen capture below.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1643099350441-97a83ffe-cbf1-42d4-89fa-75ebf3f7cd22.png?x-oss-process=image%2Fresize%2Cw_1500)

### **3\. Retrieve authorization code**

After the seller completes the authorization, Aliexpress Open Platform will return the authorization code to the callback URL address. Your application can retrieve the code and use it to get the Access Token. The sample authorization code is shown below.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1645612561392-35a4250f-8834-482b-ac5d-db3a5f5c3395.png)

**Note** : This authorization code will expire within 30 minutes. You need to use this code to get the access token before it expires.

### **4\. Get the access_token**

####  4.1 Use the **/auth/token/create** API to get the Access Token (access_token),The request example is the way to access the API through the SDK.

API documentation：

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.c6053b53IPZLjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.c6053b53IPZLjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST)

**Sample code:**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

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

#### 4.2 use the **HTTP request** to get the Access Token (access_token)

#### HTTP request documentation：

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3d2259b2zcj79W&nodeId=27493&docId=118729#/?docId=1366](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3d2259b2zcj79W&nodeId=27493&docId=118729#/?docId=1366)

### **5\. Save the token**

The access token will expire in a specific period (expires_in). Before it expires, the seller does not need to authorize the application again. You need to save the latest token properly.

### **6\. Sample of the token**

**Notes:**

1\. The “access_token” and “refresh_token” in this sample are for reference only.

2\. For those ISV which migrated from the original open platform,the "user_id" in original open platform corresponds to the "havana_id" here.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"refresh_token_valid_time": 4804563378176,

"havana_id": "17379911544",

"expire_time": 4804563378176,

"locale": "zh_CN",

"user_nick": "test1234",

"access_token": "50000000528VP2cqMgQ9h1pUf85GuepqZzuGae1891407feu3qVtfglCKlIW",

"refresh_token": "50001001928fJIbsqf6eaUuYiFkuhxlrsHiaCr116e71adsfJuZpon3oieGw",

"user_id": "200042362",

"account_platform": "seller_center",

"refresh_expires_in": 3153599922,

"expires_in": 3153599922,

"sp": "ae",

"seller_id": "200042362",

"account": "test1234@126.com",

"code": "0",

"request_id": "212a77bf16509634562801070"

}

The following table lists the parameters in the token and their description.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1651028767207-5fc92c7d-318c-46e2-a755-c6bde24ccedc.png)

## **Refresh authorization steps**

### **1\. Use “/auth/token/refresh” to refresh the access token**

The returned data structure by “/auth/token/refresh” is the same with that by getting the access token with authorization code. You will get new “access_token” and “refresh_token”. You must save the latest “refresh_token” for getting the new “access_token”. Note that the duration of the access token will be reset, but the duration of the refresh token will not be reset. After the refresh token expires, sellers need to re-authorize your application to generate new access token and refresh token.

## **Usage notes**

  1. Sellers do not need to authorize again before the token expires.
  2. If “refresh_expires_in” = 0, the access token cannot be refreshed. Only when “refresh_expires_in” > 0, you can call the /auth/token/refresh API to refresh the access token.
  3. If token needs to be refreshed, it is recommended to refresh it 30 minutes before the token expires.

---

## 中文原文

If your application needs to access the business data of Aliexpress sellers (like product and order information) through Aliexpress Open Platform, you need to get the authorization from sellers, that is, the “Access Token” required for accessing the sellers’ data. You need to guide the sellers to complete the flow of “using Aliexpress seller account to log in and authorize the application”. This process uses the international OAuth2.0 standard protocol for user authentication and authorization.

Aliexpress Open Platform adopts the “Code for token” mode, described as follows.

## **Service address**

## ![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1649404241437-f0981897-dc69-464b-8643-11c4381c3eb7.png)**Authorization steps**

The figure below shows the authorization steps:

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1643096565942-d2dd4106-af70-4b3f-955c-c9700290bd68.png)

### **1\. Concatenate authorization URL**

**Sample link for authorization:**

https://api-sg.aliexpress.com/oauth/authorize?response_type=code&force_auth=true&redirect_uri=${app call back url}&client_id=${appkey}

Note that the “client_id” and “redirect_uri” should be replaced with the ones of your own application.

The following table lists the parameters and their description.

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1689824047095-f9b44d58-fecd-41d6-b6b4-e47e2a331067.png)

### **2\. Guide sellers to authorize**

Guide a seller to open the above authorization URL through the web browser. The following window with the login panel is displayed. The permissions to be granted to the application after the authorization are listed on the left. The seller selects the country, enters seller account and password, and clicks the “Sign in And Authorize” button to complete the authorization of the application.

**Note** :

Take the following steps to complete the authorization:

1\. Authorize using the seller account and password for the MY site.

2\. Use the code returned to the callback URL to get the access token.

See the screen capture below.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1643099350441-97a83ffe-cbf1-42d4-89fa-75ebf3f7cd22.png?x-oss-process=image%2Fresize%2Cw_1500)

### **3\. Retrieve authorization code**

After the seller completes the authorization, Aliexpress Open Platform will return the authorization code to the callback URL address. Your application can retrieve the code and use it to get the Access Token. The sample authorization code is shown below.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1645612561392-35a4250f-8834-482b-ac5d-db3a5f5c3395.png)

**Note** : This authorization code will expire within 30 minutes. You need to use this code to get the access token before it expires.

### **4\. Get the access_token**

####  4.1 Use the **/auth/token/create** API to get the Access Token (access_token),The request example is the way to access the API through the SDK.

API documentation：

[https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.c6053b53IPZLjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.c6053b53IPZLjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST)

**Sample code:**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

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

#### 4.2 use the **HTTP request** to get the Access Token (access_token)

#### HTTP request documentation：

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3d2259b2zcj79W&nodeId=27493&docId=118729#/?docId=1366](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3d2259b2zcj79W&nodeId=27493&docId=118729#/?docId=1366)

### **5\. Save the token**

The access token will expire in a specific period (expires_in). Before it expires, the seller does not need to authorize the application again. You need to save the latest token properly.

### **6\. Sample of the token**

**Notes:**

1\. The “access_token” and “refresh_token” in this sample are for reference only.

2\. For those ISV which migrated from the original open platform,the "user_id" in original open platform corresponds to the "havana_id" here.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"refresh_token_valid_time": 4804563378176,

"havana_id": "17379911544",

"expire_time": 4804563378176,

"locale": "zh_CN",

"user_nick": "test1234",

"access_token": "50000000528VP2cqMgQ9h1pUf85GuepqZzuGae1891407feu3qVtfglCKlIW",

"refresh_token": "50001001928fJIbsqf6eaUuYiFkuhxlrsHiaCr116e71adsfJuZpon3oieGw",

"user_id": "200042362",

"account_platform": "seller_center",

"refresh_expires_in": 3153599922,

"expires_in": 3153599922,

"sp": "ae",

"seller_id": "200042362",

"account": "test1234@126.com",

"code": "0",

"request_id": "212a77bf16509634562801070"

}

The following table lists the parameters in the token and their description.

![](https://intranetproxy.alipay.com/skylark/lark/0/2022/png/21756395/1651028767207-5fc92c7d-318c-46e2-a755-c6bde24ccedc.png)

## **Refresh authorization steps**

### **1\. Use “/auth/token/refresh” to refresh the access token**

The returned data structure by “/auth/token/refresh” is the same with that by getting the access token with authorization code. You will get new “access_token” and “refresh_token”. You must save the latest “refresh_token” for getting the new “access_token”. Note that the duration of the access token will be reset, but the duration of the refresh token will not be reset. After the refresh token expires, sellers need to re-authorize your application to generate new access token and refresh token.

## **Usage notes**

  1. Sellers do not need to authorize again before the token expires.
  2. If “refresh_expires_in” = 0, the access token cannot be refreshed. Only when “refresh_expires_in” > 0, you can call the /auth/token/refresh API to refresh the access token.
  3. If token needs to be refreshed, it is recommended to refresh it 30 minutes before the token expires.
