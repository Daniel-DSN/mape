# Message Push service(webhook)

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1478
- **Section**: Open Platform / Overseas Developers / Webhook Guide
- **docId**: 1478
- **Author**: 伊忱
- **Last modified**: 2024-08-30 16:53:11
- **Views**: 5336

---

### Introduction：

Message Push is a service provided by the AE Open Platform to service providers (ISV)/sellers for order message status push. Currently, AE's order synchronization is done through ISV polling, which leads to issues such as rate limiting, inefficiency, and resource wastage. By configuring message push, order status changes will be pushed to the ISV's specified callback URL in the form of HTTP messages.

Previously, the App would constantly inquire whether there were any orders from the open platform, and if there were, it would provide you with all the specific order numbers within a certain time frame. After integrating message push, the App can now simply wait, and when there is an update to your order status, the open platform will deliver your order to your callback address.

### Integration Process:

#### 1：Preparing Callback HTTPS Service 

Prepare a callback URL address to receive message notifications from the development platform, for example: <https://www.example.com/test/receiveCallBack.do>

  


demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

1、Controller：

@RestController

public class PushMessageTestController {

  


  


@Autowired

private GopMessageHandlerFactory gopMessageHandlerFactory;

  


  


private static final String TEST_APP_KEY = "你的appkey";

private static final String TEST_APP_SECRET = "你的appSecret";

private static final String MESSAGE_TYPE = "message_type";

  


  


/**

* Accept GOP callback

  


* @param request

* @return

*/

@PostMapping(value = "/images/receiveCallBack.do")

public ResponseEntity<?> receiveGopCallback(HttpServletRequest request, @RequestBody String s) {

log.info("PushMessageTestController receiveCallBack s:【{}】", JSON.toJSONString(s));

String authorization = null == request.getHeader("authorization") ? null : request.getHeader("authorization");

if (null == authorization) {

return ResponseEntity.badRequest().body("authorization is null");

} else {

//Signature authentication.

String base = TEST_APP_KEY + s;

String signature = SignatureUtil.getSignature(base, TEST_APP_SECRET);

if (!authorization.equals(signature)) {

return ResponseEntity.badRequest().body("authorization Don't match");

}

}

//product_delete_message s = {"seller_id":"2060","message_type":15,"data":{"login_id":"ali****01","product_id":1000096,"product_status":"product-deleted","status_update_time":"2022-05-09 15:48:11"},"timestamp":1652082492,"site":"ae_global"}

//order_create_message s = {"seller_id":"2060","message_type":1,"data":{"login_id":"ali***01","order_status":"PLACE_ORDER_SUCCESS","trade_order_id":"30160843","status_update_time":"2022-04-19 23:18:56"},"timestamp":1650435537,"site":"ae_global"}

JSONObject jsonObject = JSON.parseObject(s);

if (jsonObject != null && jsonObject.getInteger(MESSAGE_TYPE) != null) {

AbstractGopMessageHandler messageHandler = gopMessageHandlerFactory.getMessageHandler(jsonObject.getInteger(MESSAGE_TYPE));

if (messageHandler != null) {

messageHandler.execute(jsonObject);

} else {

log.info("gop 未知消息类型 ：{} " , s);

return ResponseEntity.badRequest().build();

}

  


  


} else {

log.info("gop 消息格式异常 ：{} " , s);

return ResponseEntity.badRequest().build();

}

return ResponseEntity.ok().body(s);

}

}

  


  


2、Message processor factory：

@Component

public class GopMessageHandlerFactory {

  


  


@Autowired

public List<AbstractGopMessageHandler> messageHandlerList;

  


  


public static final Map<Integer ,AbstractGopMessageHandler> map = new HashMap<>(16);

  


  


@PostConstruct

protected void init() {

for (AbstractGopMessageHandler messageHandler : messageHandlerList) {

map.put(messageHandler.getMessageType(),messageHandler);

}

}

  


  


public AbstractGopMessageHandler getMessageHandler(Integer massageType){

return map.get(massageType);

}

}

  


  


  


  


  


  


3、Abstract message processor：

public abstract class AbstractGopMessageHandler {

/**

* MessageType

* @return

*/

public abstract Integer getMessageType();

  


  


/**

* Executor

* @param jsonObject

* @return

*/

public abstract Boolean execute(JSONObject jsonObject);

}

  


  


  


  


4、order_create_message handler：

@Component

@Slf4j

public class PlaceOrderSuccessMessageHandler extends AbstractGopMessageHandler {

@Override

public Integer getMessageType() {

return 1;

}

  


  


@Override

public Boolean execute(JSONObject jsonObject) {

log.info("收到下单成功消息 ：request data 【{}】: ", jsonObject.toJSONString());

//todo 业务逻辑

return true;

}

}

  


  


  


  


4、product_delete_message handler：

@Component

@Slf4j

public class ProductDeletedMessageHandler extends AbstractGopMessageHandler {

@Override

public Integer getMessageType() {

return 15;

}

  


  


@Override

public Boolean execute(JSONObject jsonObject) {

log.info("收到商品删除消息 ：request data 【{}】: ", jsonObject.toJSONString());

//todo 业务逻辑

re

  


Callback Data Integration

Let's take a look at an example of callback data (the data received by the callback URL):

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

POST /example/uri HTTP/1.1

Host: www.example.com

Content-Type: application/json

Content-Length: 1238

Authorization: 34f7b258df045d4ed9341850ca85b866f34828fd7d51862f11137216294a894c

{

"havana_id":"17379911544",//Corresponding original TOP platform userId.

"seller_id": "200042360",

"message_type": 1,

"data": {

"login_id": "aliqatest01",

"order_status": "PLACE_ORDER_SUCCESS",

"trade_order_id": "3016467970010843",

"status_update_time": "2022-04-19 23:18:56"

},

"timestamp": 1650435537,

"site": "ae_global"

}

  


There are several important data points to pay attention to in the callback data:

**1、Authorization:** This header field is mainly used for signature authentication. It is recommended for the ISV's callback interface to perform signature authentication to verify the authenticity of the message and prevent malicious push. The specific signature authentication method will be separately introduced below.

**2、seller_id:** Indicates the seller account to which the order belongs.

**3、message_type:** The subscribed message type in the background. Different message_type values correspond to different data structures in the "data" field.

**4、data:** Contains the relevant information data for this order or product message.

  


**Important Notes:**

  1. The callback URL must be using HTTPS.
  2. Please verify your CA certificate. You need a certificate issued by a Certificate Authority (self-signed certificates are not accepted). OV/EV level certificates are required, DV level certificates are not accepted. 
  3. AOP currently provides request signature verification to prevent callback interfaces from being flooded with fake data. If you still need to filter traffic by IP or other means, please contact Aliexpress Cloud Singapore to find domain names/IP addresses. The platform does not provide support for this.
  4. Message types and their corresponding business references: Developers can refer to the message type reference table to identify and process the subscribed business message types.



  


Message Type Reference Table:

  


  
| message type| message_type| status  
---|---|---|---  
order| TEST AE PUSH| 0| online  
  
| order successfully| 1| online  
  
| risk control 24h| 2| online  
  
| Waiting for seller’s verification| 3| online  
  
| waiting for group | 4| online  
  
| The order enters the cancellation process| 5| online  
  
| waiting for shipping| 6| online  
  
| Seller partially ships| 8| online  
  
| Waiting for buyer to receive goods| 10| online  
  
| Transaction successful| 12| online  
  
| reverse status | 20| online  
  
| ARISEreverse status changing| 25| online  
  
| QD refund successfully| 31| online  
  
| QD responsible payment| 32| online  
  
| QD payment fail| 34| online  
  
| QD order-closing| 35| online  
  
| QD refusal to pay| 36| online  
  
| QD refund| 37| online  
  
| QD order stop| 38| online  
  
| QD order unfrozen| 39| online  
  
| payment successfully| 41| online  
  
| AE-JIT Purchase order Cancel message| 42| online  
product | product delete| 15| online  
logistics| video dump message| 22| online  
video audit message| 40| online  
Waybill number change| 18| online  
  
  


  


#### 2：Configuring Message Subscription and Callback URL in AppConsole

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326469268-1aa7fcd2-c931-421f-9e24-b7bf4d4c9c99.png)

  


#### 3：Testing Callback

**success**

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326965533-76db215b-c09b-4efb-b202-a6c0dc7c81c8.png)

**fail (** At this point, it is necessary to confirm whether the callback interface is working properly.**)**

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326941459-a4f69215-20ed-42e8-ab97-f06ef41a7873.png)

  


  


####  4：Successful Receipt and Retry on Failure 

**Confirmation Mechanism**

Currently, the client is required to respond with a 200 OK HTTP status code (not the response body) to confirm the receipt of the message. If the server does not receive a 200 confirmation within 500ms, it considers the message delivery as failed. In case of failure, the server will retry pushing the message after 30 minutes, and it will retry for a maximum of 12 times before completely giving up on delivery.

**Recommended Handling Approach**

As retrying on failure can consume more system resources and amplify the message volume, it is recommended that the receiving app buffers the received messages (using a processing method that includes a buffering queue in the callback interface service). This ensures that the interface is not overwhelmed or encounters numerous timeouts when there is a high volume of callbacks. It is advised not to process the messages directly to minimize failures. If the failure rate of an app exceeds 50%, the opportunity for push notifications to that address will be suspended.

  


**Important Notes:**

1、Will a successful message be pushed again? 

No, it will not be pushed again.

2、If a message fails and is pushed after half an hour, will the status be the latest? 

Yes, before retrying, the system will first check the latest status.

3、Is there a possibility of duplicate message pushes?

Yes, due to network or other uncontrollable reasons, there may be instances of duplicate message pushes. Therefore, it is important to implement relevant idempotent handling in the callback interface processing logic.

  


### Signature Authentication Operation: 

**Signature Rules:**

The signature is generated using the HMAC-SHA256 algorithm based on the AppKey, AppSecret, and message body. It is used to verify the source of the message and its integrity. The receiving party is required to verify the signature.

After generating the signature, encode it in HEX format. The receiving party should verify the signature to ensure the integrity of the message.

/* Base = {your_app_key} + "{message_body_you_receieved}" Secret = {your_app_Secret}; */ Authorization = HEX_ENCODE(HMAC-SHA256(Base, Secret))

  


sign until：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

import org.slf4j.Logger;

import org.slf4j.LoggerFactory;

  


  


import javax.crypto.Mac;

import javax.crypto.spec.SecretKeySpec;

  


  


/**

* sign until

*/

public class SignatureUtil {

private static final String HMAC_SHA256 = "HmacSHA256";

  


private static final Logger LOGGER = LoggerFactory.getLogger(SignatureUtil.class);

  


/**

* Generate a signature based on Hmac-SHA256, and encode it in hexadecimal format.

* @param base {AppKey} + {messageBody}

* @param secret {AppSecret}

* E.g.: AppKey = 123456, AppSecret = 3412gyo124goi3124

* 收到的消息体Json ：{"seller_id":"1234567", "message_type":0, "data":{...}..}

*

* base = "123456" + "{\"seller_id\":\"1234567\", \"message_type\":0, "data":{...}..}"

* secret = 3412gyo124goi3124

* signature = getSignature(base, secret);

* signature = f3d2ca947f16a50b577c036adecd18bec126ea19cadedd59816e255d3b6104ab

* @return sign

*/

public static String getSignature(String base, String secret) {

try {

Mac sha256Hmac = Mac.getInstance(HMAC_SHA256);

SecretKeySpec secretKey = new SecretKeySpec(secret.getBytes(), HMAC_SHA256);

sha256Hmac.init(secretKey);

return byteArraytoHexString(sha256Hmac.doFinal(base.getBytes()));

} catch (Exception e) {

LOGGER.error("Failed to generate signature");

}

return null;

  


}

  


/**

* Hexadecimal Encode

* @param bytes

* @return

*/

private static String byteArraytoHexString(byte[] bytes) {

if(bytes == null) {

return null;

}

StringBuilder sb = new StringBuilder();

String stmp;

for (byte aByte : bytes) {

stmp = Integer.toHexString(aByte & 0XFF);

if (stmp.length() == 1) {

sb.append('0');

}

sb.append(stmp);

}

return sb.toString().toLowerCase();

}

Note:

1、Is the signature mandatory? 

Answer: It is not mandatory, but highly recommended.

2、What is this for? How do I use this code? 

Answer: This is an algorithm to generate a string. After receiving a message, the client can use the same algorithm to regenerate the same string and compare it with the string received from the server to verify the integrity of the message and the identity of the sender. Additionally, if you are using Java, you can simply copy the code and generate the signature as instructed upon receiving the request. Then, compare it with the "Authorization" header.

  


### FAQ：

Q: If a certain SellerId did not receive any push notifications? 

A: Before pushing the message, the system checks the authorization relationship between the SellerId and the AppKey on the platform. If a SellerId does not receive any push notifications, verify the validity of the Seller and App's token. 

  


Q: Does it support multi-endpoint push? 

A: A single AppKey can only be bound to one push endpoint. If a Seller subscribes to more than one app and holds valid authorizations, all of the apps can receive orders from that Seller. 

  


Q: If the push failed even after 12 retries, how can we obtain the failed orders? Is there a query interface? 

A: First of all, for the majority of orders hosted on mainstream cloud servers in China, 99.8% are successfully pushed within the first attempt and 100% within 3 attempts. The extreme case of 12 consecutive failed attempts is highly unlikely. Even if there is a sudden network fluctuation, there is sufficient time for recovery within the 6-hour span of the 12 attempts. Therefore, the probability of all 12 attempts failing is very low. But what if it does happen? In such a case, we still provide a pull interface for the app to retrieve orders periodically for reconciliation. However, the QPS (queries per second) limit for this method is more stringent compared to pure pulling. In conclusion, our recommended consumption method is to prioritize push and use pull as a fallback. 

  


Q: How is the 500ms calculated? What should we do if it frequently exceeds 500ms due to poor network conditions? 

A: Do not consume order messages synchronously. Store them in a buffer and then consume them. Based on current observations, the response time (RT) for mainstream cloud servers in China is within 200ms. For network fluctuations, there is a 12-retry compensation mechanism. 

  


Q: Can the callback URL be changed after configuration? Should the callback for testing and production be differentiated? 

A: The callback URL can be changed. There is minimal necessity for a separate testing callback because your existing order flow is based on pulling and is completely separate from this callback. You can directly use a single callback URL. 

  


Q: Duplicate push notifications are received? 

A: If you notice a large number of duplicates, please verify if the trade_order_id field in the duplicate messages is the same. The push service guarantees at least one delivery, so a small number of duplicates are normal. Implement idempotent consumption to handle duplicates. 

  


Q: We used the example you provided for signature verification, but the signatures don't match? 

A: Many developers have reported issues with the sample code we provided. If you have already checked all the possibilities below and are still encountering issues, please reach out to us again. Do not couple the signature verification logic with the business logic. We recommend designing the signature verification using the Chain of Responsibility pattern, where signature verification is one link in the chain. Some developers map the fields in the body to an object and then deserialize the object. This approach relies on the order of object parsing and may vary depending on the parsing library used, leading to potential issues. Moreover, this approach tightly couples the signature logic with the business logic and can become cumbersome when the messages are updated or iterated upon. If everything seems fine, pay attention to the AppSec value. If the issue persists, try resetting the AppSec. 

  


Q: We are receiving orders or order data with significant delays? 

A: This situation may be caused by interface delays resulting in failed real-time compensation for a large volume of data. Some servers deployed in China may have this issue, so consider forwarding the data.

---

## 中文原文

### Introduction：

Message Push is a service provided by the AE Open Platform to service providers (ISV)/sellers for order message status push. Currently, AE's order synchronization is done through ISV polling, which leads to issues such as rate limiting, inefficiency, and resource wastage. By configuring message push, order status changes will be pushed to the ISV's specified callback URL in the form of HTTP messages.

Previously, the App would constantly inquire whether there were any orders from the open platform, and if there were, it would provide you with all the specific order numbers within a certain time frame. After integrating message push, the App can now simply wait, and when there is an update to your order status, the open platform will deliver your order to your callback address.

### Integration Process:

#### 1：Preparing Callback HTTPS Service 

Prepare a callback URL address to receive message notifications from the development platform, for example: <https://www.example.com/test/receiveCallBack.do>

  


demo

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

1、Controller：

@RestController

public class PushMessageTestController {

  


@Autowired

private GopMessageHandlerFactory gopMessageHandlerFactory;

  


private static final String TEST_APP_KEY = "你的appkey";

private static final String TEST_APP_SECRET = "你的appSecret";

private static final String MESSAGE_TYPE = "message_type";

  


/**

* Accept GOP callback

  


* @param request

* @return

*/

@PostMapping(value = "/images/receiveCallBack.do")

public ResponseEntity<?> receiveGopCallback(HttpServletRequest request, @RequestBody String s) {

log.info("PushMessageTestController receiveCallBack s:【{}】", JSON.toJSONString(s));

String authorization = null == request.getHeader("authorization") ? null : request.getHeader("authorization");

if (null == authorization) {

return ResponseEntity.badRequest().body("authorization is null");

} else {

//Signature authentication.

String base = TEST_APP_KEY + s;

String signature = SignatureUtil.getSignature(base, TEST_APP_SECRET);

if (!authorization.equals(signature)) {

return ResponseEntity.badRequest().body("authorization Don't match");

}

}

//product_delete_message s = {"seller_id":"2060","message_type":15,"data":{"login_id":"ali****01","product_id":1000096,"product_status":"product-deleted","status_update_time":"2022-05-09 15:48:11"},"timestamp":1652082492,"site":"ae_global"}

//order_create_message s = {"seller_id":"2060","message_type":1,"data":{"login_id":"ali***01","order_status":"PLACE_ORDER_SUCCESS","trade_order_id":"30160843","status_update_time":"2022-04-19 23:18:56"},"timestamp":1650435537,"site":"ae_global"}

JSONObject jsonObject = JSON.parseObject(s);

if (jsonObject != null && jsonObject.getInteger(MESSAGE_TYPE) != null) {

AbstractGopMessageHandler messageHandler = gopMessageHandlerFactory.getMessageHandler(jsonObject.getInteger(MESSAGE_TYPE));

if (messageHandler != null) {

messageHandler.execute(jsonObject);

} else {

log.info("gop 未知消息类型 ：{} " , s);

return ResponseEntity.badRequest().build();

}

  


} else {

log.info("gop 消息格式异常 ：{} " , s);

return ResponseEntity.badRequest().build();

}

return ResponseEntity.ok().body(s);

}

}

  


2、Message processor factory：

@Component

public class GopMessageHandlerFactory {

  


@Autowired

public List<AbstractGopMessageHandler> messageHandlerList;

  


public static final Map<Integer ,AbstractGopMessageHandler> map = new HashMap<>(16);

  


@PostConstruct

protected void init() {

for (AbstractGopMessageHandler messageHandler : messageHandlerList) {

map.put(messageHandler.getMessageType(),messageHandler);

}

}

  


public AbstractGopMessageHandler getMessageHandler(Integer massageType){

return map.get(massageType);

}

}

  


  


  


3、Abstract message processor：

public abstract class AbstractGopMessageHandler {

/**

* MessageType

* @return

*/

public abstract Integer getMessageType();

  


/**

* Executor

* @param jsonObject

* @return

*/

public abstract Boolean execute(JSONObject jsonObject);

}

  


  


4、order_create_message handler：

@Component

@Slf4j

public class PlaceOrderSuccessMessageHandler extends AbstractGopMessageHandler {

@Override

public Integer getMessageType() {

return 1;

}

  


@Override

public Boolean execute(JSONObject jsonObject) {

log.info("收到下单成功消息 ：request data 【{}】: ", jsonObject.toJSONString());

//todo 业务逻辑

return true;

}

}

  


  


4、product_delete_message handler：

@Component

@Slf4j

public class ProductDeletedMessageHandler extends AbstractGopMessageHandler {

@Override

public Integer getMessageType() {

return 15;

}

  


@Override

public Boolean execute(JSONObject jsonObject) {

log.info("收到商品删除消息 ：request data 【{}】: ", jsonObject.toJSONString());

//todo 业务逻辑

return true;

}

}

  


Callback Data Integration

Let's take a look at an example of callback data (the data received by the callback URL):

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

POST /example/uri HTTP/1.1

Host: www.example.com

Content-Type: application/json

Content-Length: 1238

Authorization: 34f7b258df045d4ed9341850ca85b866f34828fd7d51862f11137216294a894c

{

"havana_id":"17379911544",//Corresponding original TOP platform userId.

"seller_id": "200042360",

"message_type": 1,

"data": {

"login_id": "aliqatest01",

"order_status": "PLACE_ORDER_SUCCESS",

"trade_order_id": "3016467970010843",

"status_update_time": "2022-04-19 23:18:56"

},

"timestamp": 1650435537,

"site": "ae_global"

}

  


There are several important data points to pay attention to in the callback data:

**1、Authorization:** This header field is mainly used for signature authentication. It is recommended for the ISV's callback interface to perform signature authentication to verify the authenticity of the message and prevent malicious push. The specific signature authentication method will be separately introduced below.

**2、seller_id:** Indicates the seller account to which the order belongs.

**3、message_type:** The subscribed message type in the background. Different message_type values correspond to different data structures in the "data" field.

**4、data:** Contains the relevant information data for this order or product message.

  


**Important Notes:**

  1. The callback URL must be using HTTPS.
  2. Please verify your CA certificate. You need a certificate issued by a Certificate Authority (self-signed certificates are not accepted). OV/EV level certificates are required, DV level certificates are not accepted. 
  3. AOP currently provides request signature verification to prevent callback interfaces from being flooded with fake data. If you still need to filter traffic by IP or other means, please contact Aliexpress Cloud Singapore to find domain names/IP addresses. The platform does not provide support for this.
  4. Message types and their corresponding business references: Developers can refer to the message type reference table to identify and process the subscribed business message types.



  


Message Type Reference Table:

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326331928-41762fa3-63ca-4320-937a-38e75661cc93.png)

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326338615-bec712f6-1770-4904-9995-f6388b6164e1.png)

  


#### 2：Configuring Message Subscription and Callback URL in AppConsole

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326469268-1aa7fcd2-c931-421f-9e24-b7bf4d4c9c99.png)

  


#### 3：Testing Callback

**success**

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326965533-76db215b-c09b-4efb-b202-a6c0dc7c81c8.png)

**fail (** At this point, it is necessary to confirm whether the callback interface is working properly.**)**

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1701326941459-a4f69215-20ed-42e8-ab97-f06ef41a7873.png)

  


  


####  4：Successful Receipt and Retry on Failure 

**Confirmation Mechanism**

Currently, the client is required to respond with a 200 OK HTTP status code (not the response body) to confirm the receipt of the message. If the server does not receive a 200 confirmation within 500ms, it considers the message delivery as failed. In case of failure, the server will retry pushing the message after 30 minutes, and it will retry for a maximum of 12 times before completely giving up on delivery.

**Recommended Handling Approach**

As retrying on failure can consume more system resources and amplify the message volume, it is recommended that the receiving app buffers the received messages (using a processing method that includes a buffering queue in the callback interface service). This ensures that the interface is not overwhelmed or encounters numerous timeouts when there is a high volume of callbacks. It is advised not to process the messages directly to minimize failures. If the failure rate of an app exceeds 50%, the opportunity for push notifications to that address will be suspended.

  


**Important Notes:**

1、Will a successful message be pushed again? 

No, it will not be pushed again.

2、If a message fails and is pushed after half an hour, will the status be the latest? 

Yes, before retrying, the system will first check the latest status.

3、Is there a possibility of duplicate message pushes?

Yes, due to network or other uncontrollable reasons, there may be instances of duplicate message pushes. Therefore, it is important to implement relevant idempotent handling in the callback interface processing logic.

  


### Signature Authentication Operation: 

**Signature Rules:**

The signature is generated using the HMAC-SHA256 algorithm based on the AppKey, AppSecret, and message body. It is used to verify the source of the message and its integrity. The receiving party is required to verify the signature.

After generating the signature, encode it in HEX format. The receiving party should verify the signature to ensure the integrity of the message.

/* Base = {your_app_key} + "{message_body_you_receieved}" Secret = {your_app_Secret}; */ Authorization = HEX_ENCODE(HMAC-SHA256(Base, Secret))

  


sign until：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

import org.slf4j.Logger;

import org.slf4j.LoggerFactory;

  


import javax.crypto.Mac;

import javax.crypto.spec.SecretKeySpec;

  


/**

* sign until

*/

public class SignatureUtil {

private static final String HMAC_SHA256 = "HmacSHA256";

  


private static final Logger LOGGER = LoggerFactory.getLogger(SignatureUtil.class);

  


/**

* Generate a signature based on Hmac-SHA256, and encode it in hexadecimal format.

* @param base {AppKey} + {messageBody}

* @param secret {AppSecret}

* E.g.: AppKey = 123456, AppSecret = 3412gyo124goi3124

* 收到的消息体Json ：{"seller_id":"1234567", "message_type":0, "data":{...}..}

*

* base = "123456" + "{\"seller_id\":\"1234567\", \"message_type\":0, "data":{...}..}"

* secret = 3412gyo124goi3124

* signature = getSignature(base, secret);

* signature = f3d2ca947f16a50b577c036adecd18bec126ea19cadedd59816e255d3b6104ab

* @return sign

*/

public static String getSignature(String base, String secret) {

try {

Mac sha256Hmac = Mac.getInstance(HMAC_SHA256);

SecretKeySpec secretKey = new SecretKeySpec(secret.getBytes(), HMAC_SHA256);

sha256Hmac.init(secretKey);

return byteArraytoHexString(sha256Hmac.doFinal(base.getBytes()));

} catch (Exception e) {

LOGGER.error("Failed to generate signature");

}

return null;

  


}

  


/**

* Hexadecimal Encode

* @param bytes

* @return

*/

private static String byteArraytoHexString(byte[] bytes) {

if(bytes == null) {

return null;

}

StringBuilder sb = new StringBuilder();

String stmp;

for (byte aByte : bytes) {

stmp = Integer.toHexString(aByte & 0XFF);

if (stmp.length() == 1) {

sb.append('0');

}

sb.append(stmp);

}

return sb.toString().toLowerCase();

}

}

Note:

1、Is the signature mandatory? 

Answer: It is not mandatory, but highly recommended.

2、What is this for? How do I use this code? 

Answer: This is an algorithm to generate a string. After receiving a message, the client can use the same algorithm to regenerate the same string and compare it with the string received from the server to verify the integrity of the message and the identity of the sender. Additionally, if you are using Java, you can simply copy the code and generate the signature as instructed upon receiving the request. Then, compare it with the "Authorization" header.

  


### FAQ：

Q: If a certain SellerId did not receive any push notifications? 

A: Before pushing the message, the system checks the authorization relationship between the SellerId and the AppKey on the platform. If a SellerId does not receive any push notifications, verify the validity of the Seller and App's token. 

  


Q: Does it support multi-endpoint push? 

A: A single AppKey can only be bound to one push endpoint. If a Seller subscribes to more than one app and holds valid authorizations, all of the apps can receive orders from that Seller. 

  


Q: If the push failed even after 12 retries, how can we obtain the failed orders? Is there a query interface? 

A: First of all, for the majority of orders hosted on mainstream cloud servers in China, 99.8% are successfully pushed within the first attempt and 100% within 3 attempts. The extreme case of 12 consecutive failed attempts is highly unlikely. Even if there is a sudden network fluctuation, there is sufficient time for recovery within the 6-hour span of the 12 attempts. Therefore, the probability of all 12 attempts failing is very low. But what if it does happen? In such a case, we still provide a pull interface for the app to retrieve orders periodically for reconciliation. However, the QPS (queries per second) limit for this method is more stringent compared to pure pulling. In conclusion, our recommended consumption method is to prioritize push and use pull as a fallback. 

  


Q: How is the 500ms calculated? What should we do if it frequently exceeds 500ms due to poor network conditions? 

A: Do not consume order messages synchronously. Store them in a buffer and then consume them. Based on current observations, the response time (RT) for mainstream cloud servers in China is within 200ms. For network fluctuations, there is a 12-retry compensation mechanism. 

  


Q: Can the callback URL be changed after configuration? Should the callback for testing and production be differentiated? 

A: The callback URL can be changed. There is minimal necessity for a separate testing callback because your existing order flow is based on pulling and is completely separate from this callback. You can directly use a single callback URL. 

  


Q: Duplicate push notifications are received? 

A: If you notice a large number of duplicates, please verify if the trade_order_id field in the duplicate messages is the same. The push service guarantees at least one delivery, so a small number of duplicates are normal. Implement idempotent consumption to handle duplicates. 

  


Q: We used the example you provided for signature verification, but the signatures don't match? 

A: Many developers have reported issues with the sample code we provided. If you have already checked all the possibilities below and are still encountering issues, please reach out to us again. Do not couple the signature verification logic with the business logic. We recommend designing the signature verification using the Chain of Responsibility pattern, where signature verification is one link in the chain. Some developers map the fields in the body to an object and then deserialize the object. This approach relies on the order of object parsing and may vary depending on the parsing library used, leading to potential issues. Moreover, this approach tightly couples the signature logic with the business logic and can become cumbersome when the messages are updated or iterated upon. If everything seems fine, pay attention to the AppSec value. If the issue persists, try resetting the AppSec. 

  


Q: We are receiving orders or order data with significant delays? 

A: This situation may be caused by interface delays resulting in failed real-time compensation for a large volume of data. Some servers deployed in China may have this issue, so consider forwarding the data.
