# AI Suite iframe Tool Access Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1545
- **Section**: Open Platform / Only for Chinese developers / FAQ / Other
- **docId**: 1545
- **Author**: WB855413
- **Last modified**: 2024-02-29 10:07:47
- **Views**: 1372

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# **iframe工具接入指南**

  


  


**注意事项**

通过iframe产出的图片URL请及时转存，避免图片过期导致失效

  


  


**背景和方案概述**

  


  


**背景：**

场景图和卖点图是比较复杂的图片生成流程， 因此我们提供编辑器的方式给到开发者来使用。为了屏蔽复杂的编辑器的内部逻辑，我们通过提供一个iframe的方案给到集成方嵌入到页面里。 

  


  


**方案概述：**

iframe 内部页面在调用 SPI 接口时，先通过 postMessage 将此次请求的参数发到父页面， 父页面监听到此消息后，将参数透传给 ISV 服务端，ISV 服务端通过 开放平台提供的 java util 方法生成签名， 父页面将签名返回到 iframe 内部，iframe 内部再继续以此签名发起 SPI 请求。

将请求参数ISV服务端

加签方法由开放平台![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107662809__tGxq.png)

  


  


  


**方案分拆：**

  


整体调用流程：

1ISV前端发起请求，调用ISV服务端实现的加签接口，服务端返回加签后字符串

2前端携带签名字符串和接口所需参数，调用开放平台上购买的api，开平验签通过并调用api。

每次请求都会先调用signature加签，再正式调用api。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107691407__jVOJ.png)

  


  


  


  


  


**iframe页面效果展示**

  


  


**卖点图**

SADEME

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107706556__isnb.png)

  


  


  


**场景图**

场

厅一

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107721486__4s3Z.png)

  


  


  


**衣生模特**

点![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107736814__TUFS.png)

  


  


  


**图片翻译**

DISASSEMBLYANDASSEMBLYMAKESTORAGEEASLER

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107750602__DiZO.png)

  


  


  


**接入准备:**

  


  


**Step1：在开放平台上进行API的购买和权限申请**

购买对应的api（包含不收费api和收费api）

  


卖点图所需付费api

/A![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107919362__mpzS.png)

  


  


场景图所需付费api

/AI/IMAGE/BACKGRO![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709107894724__JQZZ.png)

  


  


  


**Step2：购买/权限申请拿到appKey和appSecret**

申请对应的appKey和appSecret用于加签和api的调用（后续会详细展开）

  


  


  


**Step3：前端SDK获取**

获取前端sdk，具体参考文档：<https://g.alicdn.com/code/npm/@ali/intl-op-frame-sdk/0.1.0/index.html#/guide>

目前是<https://g.alicdn.com/code/npm/@ali/intl-op-frame-sdk/0.1.0/main.min.js>

后续前端提供html页面需要

  


  


  


**Step4（服务端准备工作）：**

1实现加签逻辑，提供加签接口

2提供iframe页面访问接口（提供返回静态资源的接口）

  


  


**加签逻辑实现示例**

后续html页面需要用到加签接口的路径，如示例的"/mock/signature"

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

@PostMapping(value = "/mock/signature")

public SignResponse signature(@RequestBody SignRequest signRequest) {

return SignatureService.getSignResponse(signRequest.getParams(), signRequest.getApi());

}

####   


#### 加签逻辑接口的出入参

  


**入参 SignRequest**

前端页面无需关心调用传参，由sdk发起

  


SignRequest

**参数含义**| **参数名称**| **参数类型**| **是否必传**| **说明**  
---|---|---|---|---  
params| 加签所需参数| Map<String, String>|   
|   
  
api| api路径| String|   
|   
  
  
  


加签接口入参示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

@Data

public class SignRequest {

Map<String, String> params;

String api;

}

  


  


**出参 SignResponse**

  


SignResponse

**参数含义**| **参数名称**| **参数类型**| **说明**  
---|---|---|---  
appKey| appKey| String|   
  
targetAppKey| appKey| String|   
  
signMethod| 加签方法| String|   
  
timestamp| 时间戳| Long|   
  
signStr| 加签后字符串| String|   
  
  
  


加签接口出参示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

@Data

@Builder

@AllArgsConstructor

@NoArgsConstructor

public class SignResponse implements Serializable {

private String appKey;

private String targetAppKey;

private String signMethod;

private Long timestamp;

private String signStr;

}

  


**加签逻辑具体实现**

APP_KEY和SECRET_KEY 由接入的isv提供 即**Step2** 申请的appKey和appSecret

实现示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

package com.aidc.api.hub.gateway.web.service;

  


import com.aidc.api.hub.gateway.web.dto.SignResponse;

import com.global.iop.util.IopUtils;

import lombok.extern.slf4j.Slf4j;

import org.apache.commons.lang.StringUtils;

import org.springframework.stereotype.Service;

  


import javax.crypto.Mac;

import javax.crypto.SecretKey;

import javax.crypto.spec.SecretKeySpec;

import java.io.IOException;

import java.util.*;

  


/**

* @author yixuan

* @date 2023/12/4 15:28

*/

  


@Slf4j

@Service

public class SignatureService {

public static final String CHARSET_UTF8 = "UTF-8";

public static final String SIGN_METHOD_SHA256 = "sha256";

public static final String SIGN_METHOD_HMAC_SHA256 = "HmacSHA256";

  


public static final String SECRET_KEY= "xxxxxxxxxxxxxxxxxxxxxxxxx";

public static final String APP_KEY= "xxxxxx";

  


public static SignResponse getSignResponse(Map<String, String> params, String api) {

try {

Date date = new Date();

long time = date.getTime();

params.put("app_key", APP_KEY);

params.put("sign_method", SIGN_METHOD_SHA256);

params.put("timestamp", String.valueOf(time));

String signStr = signApiRequest(params, SECRET_KEY, SIGN_METHOD_SHA256, api);

// log.info("sdk sign is {}, my sign is{}", str, signStr);

return SignResponse.builder().signStr(signStr).appKey(APP_KEY).targetAppKey(APP_KEY).signMethod(SIGN_METHOD_SHA256).timestamp(time).build();

} catch (IOException e) {

log.error("generate sign error!",e);

}

return null;

}

  


/**

* 加签具体实现

* @param params

* @param appSecret

* @param signMethod

* @param apiName

* @return

* @throws IOException

*/

public static String signApiRequest(Map<String, String> params, String appSecret, String signMethod, String apiName) throws IOException {

  


// 第一步：检查参数是否已经排序

String[] keys = params.keySet().toArray(new String[0]);

Arrays.sort(keys);

  


// 第二步：把所有参数名和参数值串在一起

StringBuilder query = new StringBuilder();

  


// 如果是调用新平台注册方法，请执行第三步，直接拼接方法名

// 第三步：将API名拼接在字符串开头

query.append(apiName);

  


for (String key : keys) {

String value = params.get(key);

if (StringUtils.isNotBlank(key) && StringUtils.isNotBlank(value)) {

query.append(key).append(value);

}

}

  


// 第四步：使用加密算法

byte[] bytes = null;

  


if (signMethod.equals(SIGN_METHOD_SHA256)) {

log.info("query is {}", query.toString());

bytes = encryptHMACSHA256(query.toString(), appSecret);

}

  


// 第五步：把二进制转化为大写的十六进制(正确签名应该为32大写字符串，此方法需要时使用)

return byte2hex(bytes);

}

  


  


/**

* 加密实现

* @param data

* @param secret

* @return

* @throws IOException

*/

private static byte[] encryptHMACSHA256(String data, String secret) throws IOException {

byte[] bytes;

try {

SecretKey secretKey = new SecretKeySpec(secret.getBytes(CHARSET_UTF8), SIGN_METHOD_HMAC_SHA256);

Mac mac = Mac.getInstance(secretKey.getAlgorithm());

mac.init(secretKey);

bytes = mac.doFinal(data.getBytes(CHARSET_UTF8));

} catch (Exception gse) {

throw new IOException(gse.toString());

}

return bytes;

}

  


}

  


  


  


**提供iframe页面访问接口示例**

实现一个html，用于访问。

  


  


**iframe访问接口**

传入字段名不作限制，但需与html保持统一

入参payloadString 为前端拼接后参数。

iframeTest为html页面。

传参方式和接口实现方式不固定，但需保证服务端接口能接受前端传参和返回页面。

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

@RequestMapping("/iframe")

public String forIframeTest(Model model, @RequestParam(value = "payloadString", required = false) String payloadString) throws UnsupportedEncodingException {

  


model.addAttribute("payloadString", URLEncoder.encode(payloadString, "UTF-8"));

  


return "iframeTest";

}

  


**iframe图片翻译接口**

本接口使用于图翻iframe编辑器 内部逻辑调用，如果isv需要使用当前接口可通过HSF方式调用，详情咨询

[@橙楼](https://aliyuque.antfin.com/gaohu.dgh)

  


描述：实时完成符合当地用户语言习惯的图片翻译。

**Parameter:**

参数名称| 类型| 是否必传| 描述  
---|---|---|---  
imageUrl| String| Yes| 原图 URL  
sourceLanguage| String| Yes| 源语种， (en/zh)  
targetLanguage| String| Yes| 目标语种 (en/cn/es/fr/pt/ko/vi/ms/th/fil/ru/PK/id/ar/tr 等.)  
translatingTextInTheProduct| Boolean| Yes| 是否翻译商品主体上文字（false=不翻译商品主体上文字（默认），true=翻译商品主体上文字）  
  
  


返回结果

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

//翻译后的图片路径

"imageUrl": "https://nhci-aigc.oss-cn-zhangjiakou.aliyuncs.com/ppc-records%2Fimage-translation%2Fe29f75c2-c198-11ee-b9fa-00163e0209e0.png?OSSAccessKeyId=LTAI5tCv9DpB7gYic1oGsAyv&Expires=4923529289&Signature=ZcR1FUnBMUDTgGovUSiHWeaMTNo%3D",

"imageEditorId": "e37700f0-c198-11ee-b9fa-00163e0209e0" //图片json数据id

},

"requestId": "2104256617068572778345457e1d8e",

"success": true,

"resCode": 200,

"resMessage": "success",

"code": "0",

"request_id": "2141214d17068572785746083"

}

  


**iframe图翻图片数据查询接口**

本接口使用于图翻iframe编辑器 内部逻辑调用，如果isv需要使用当前接口可通过HSF方式调用，详情咨询

[@赵帅文](https://aliyuque.antfin.com/wb-zsw365994)

  


描述：实时完成符合当地用户语言习惯的图片翻译

参数名称| 类型| 是否必传| 描述  
---|---|---|---  
imageEditorId| String| Yes| 图片数据id  
  
  


返回结果

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

//图片json数据，编辑器使用

"imageEditor": "{\"id\":\"e37700f0-c198-11ee-b9fa-00163e0209e0\",\"language\":\"en\",\"type\":\"template\",\"layers\":[{\"type\":\"image\",\"top\":889,\"left\":665,\"width\":1330,\"height\":1778,\"scaleX\":1,\"scaleY\":1,\"selectable\":false,\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"15a2bd48-b843-4aec-bdb9-8bfbc59b4208\",\"src\":\"https://nhci-aigc.oss-cn-zhangjiakou.aliyuncs.com/ppc-records%2Fimage-translation%2Fe14567cc-c198-11ee-8a63-00163e0209e0.png?OSSAccessKeyId=LTAI5tCv9DpB7gYic1oGsAyv&Expires=4923529286&Signature=sTNL9zc9xYVuRO5vyH0eDtPqsxM%3D\",\"zIndex\":1},{\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"id\":\"928e8f2c-56b1-4d4e-b9d4-33fd45c316dc\",\"type\":\"text\",\"top\":474.5,\"left\":663.5,\"width\":463,\"height\":51,\"fontSize\":38,\"content\":\"Matte anti-rust treatment\",\"originalFontSize\":51,\"scaleX\":1,\"scaleY\":1,\"fontFamily\":\"AliexpressSansSEA\",\"textAlign\":\"left\",\"fontStyle\":\"normal\",\"fontWeight\":\"normal\",\"color\":\"#000000\",\"backgroundColor\":\"transparent\",\"textDecoration\":\"none\",\"zIndex\":4,\"refId\":\"6ca0dce9-eadf-46fe-b634-5baa1c7e8f32\"},{\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"6ca0dce9-eadf-46fe-b634-5baa1c7e8f32\",\"type\":\"image\",\"top\":474.5,\"left\":663.5,\"width\":483,\"height\":81,\"scaleX\":1,\"scaleY\":1,\"src\":\"https://imagine-oss.oss-accelerate.aliyuncs.com/compose/d70ef916-6f00-4e8e-b420-db78133e10c8.png?OSSAccessKeyId=LTAI5tR9CxJh5q35LYbhGAeT&Expires=4923529290&Signature=6jqnLyky3Ez8hELatJC7Uyq%2Bykc%3D\",\"zIndex\":4,\"refId\":\"928e8f2c-56b1-4d4e-b9d4-33fd45c316dc\"},{\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"id\":\"32d8dd1a-691b-46da-b35b-387034f62c1b\",\"type\":\"text\",\"top\":385,\"left\":662,\"width\":1072,\"height\":50,\"fontSize\":23,\"content\":\"The cutter bar is made of chrome vanadium steel with overall heat treatment and high hardness.\",\"originalFontSize\":50,\"scaleX\":1,\"scaleY\":1,\"fontFamily\":\"AliexpressSansSEA\",\"textAlign\":\"left\",\"fontStyle\":\"normal\",\"fontWeight\":\"normal\",\"color\":\"#000000\",\"backgroundColor\":\"transparent\",\"textDecoration\":\"none\",\"zIndex\":3,\"refId\":\"36c93b43-9191-4f23-a409-48aef16852e4\"},{\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"36c93b43-9191-4f23-a409-48aef16852e4\",\"type\":\"image\",\"top\":385,\"left\":662,\"width\":1092,\"height\":80,\"scaleX\":1,\"scaleY\":1,\"src\":\"https://imagine-oss.oss-accelerate.aliyuncs.com/compose/1609e179-781b-4b4e-a6e8-1997c2380ae6.png?OSSAccessKeyId=LTAI5tR9CxJh5q35LYbhGAeT&Expires=4923529290&Signature=rtbbioIK68oSIBTTyPPhyPIx7Hs%3D\",\"zIndex\":3,\"refId\":\"32d8dd1a-691b-46da-b35b-387034f62c1b\"},{\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"id\":\"272aa6d1-cb88-4d1d-8f51-6bc2931e7b96\",\"type\":\"text\",\"top\":1593.5,\"left\":330,\"width\":328,\"height\":253,\"fontSize\":43,\"content\":\"T40 T30 T27 T25\",\"originalFontSize\":253,\"scaleX\":1,\"scaleY\":1,\"fontFamily\":\"AliexpressSansSEA\",\"textAlign\":\"left\",\"fontStyle\":\"normal\",\"fontWeight\":\"normal\",\"color\":\"#000000\",\"backgroundColor\":\"transparent\",\"textDecoration\":\"none\",\"zIndex\":5,\"refId\":\"e1af0a7f-90b6-4203-b531-06f1e7a4f7c6\"},{\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"e1af0a7f-90b6-4203-b531-06f1e7a4f7c6\",\"type\":\"image\",\"top\":1584.5,\"left\":330,\"width\":428,\"height\":385,\"scaleX\":1,\"scaleY\":1,\"src\":\"https://imagine-oss.oss-accelerate.aliyuncs.com/compose/2b954656-25d3-4773-8264-74842cae6e5b.png?OSSAccessKeyId=LTAI5tR9CxJh5q35LYbhGAeT&Expires=4923529290&Signature=LbXZUlNeZeoaA3711mVJsWgUvek%3D\",\"zIndex\":5,\"refId\":\"272aa6d1-cb88-4d1d-8f51-6bc2931e7b96\"},{\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"id\":\"001606d3-18f7-4d8a-a0ee-de89595b3849\",\"type\":\"text\",\"top\":1671,\"left\":367.5,\"width\":73,\"height\":80,\"fontSize\":44,\"content\":\"T10\",\"originalFontSize\":80,\"scaleX\":1,\"scaleY\":1,\"fontFamily\":\"AliexpressSansSEA\",\"textAlign\":\"left\",\"fontStyle\":\"normal\",\"fontWeight\":\"normal\",\"color\":\"#000000\",\"backgroundColor\":\"transparent\",\"textDecoration\":\"none\",\"zIndex\":6,\"refId\":\"9d28e04c-28f5-476d-8af5-5d3bec47ac59\"},{\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"9d28e04c-28f5-476d-8af5-5d3bec47ac59\",\"type\":\"image\",\"top\":1671,\"left\":367.5,\"width\":105,\"height\":128,\"scaleX\":1,\"scaleY\":1,\"src\":\"https://imagine-oss.oss-accelerate.aliyuncs.com/compose/06571b6e-4b16-4c50-8e81-2965ed91b246.png?OSSAccessKeyId=LTAI5tR9CxJh5q35LYbhGAeT&Expires=4923529290&Signature=fkiJTeGI0XM%2FxTPcEmI5nG%2FpvNE%3D\",\"zIndex\":6,\"refId\":\"001606d3-18f7-4d8a-a0ee-de89595b3849\"},{\"visible\":true,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"id\":\"a437ef2d-db6a-4a36-9f1c-2ba4c553fff2\",\"type\":\"text\",\"top\":215.5,\"left\":663.5,\"width\":1195,\"height\":137,\"fontSize\":45,\"content\":\"High quality chrome vanadium steel with high hardness\",\"originalFontSize\":137,\"scaleX\":1,\"scaleY\":1,\"fontFamily\":\"AliexpressSansSEA\",\"textAlign\":\"left\",\"fontStyle\":\"normal\",\"fontWeight\":\"normal\",\"color\":\"#000000\",\"backgroundColor\":\"transparent\",\"textDecoration\":\"none\",\"zIndex\":2,\"refId\":\"2e39ecec-66ee-432f-86c8-310bb25d6052\"},{\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":true,\"id\":\"2e39ecec-66ee-432f-86c8-310bb25d6052\",\"type\":\"image\",\"top\":215.5,\"left\":663.5,\"width\":1249,\"height\":219,\"scaleX\":1,\"scaleY\":1,\"src\":\"https://imagine-oss.oss-accelerate.aliyuncs.com/compose/c2d20b1e-075d-49fb-8e27-f3d75140e50d.png?OSSAccessKeyId=LTAI5tR9CxJh5q35LYbhGAeT&Expires=4923529290&Signature=yPmpKCYEN8MOlTeJ1EHHyLBOj78%3D\",\"zIndex\":2,\"refId\":\"a437ef2d-db6a-4a36-9f1c-2ba4c553fff2\"},{\"id\":\"30d53302-e10e-40b7-874b-86ea1fc40bf8\",\"type\":\"image\",\"top\":889,\"left\":665,\"width\":1330,\"height\":1778,\"scaleX\":1,\"scaleY\":1,\"selectable\":false,\"visible\":false,\"opacity\":1,\"rotate\":0,\"flipX\":false,\"flipY\":false,\"locked\":false,\"src\":\"https://img.alicdn.com/imgextra/i1/O1CN01IwZMbI1CRlods5BYA_!!6000000000078-0-tps-1330-1778.jpg\",\"zIndex\":12,\"label\":\"original\"}],\"width\":1330,\"height\":1778,\"backgroundColor\":\"transparent\"}",

"imageEditorId": "e37700f0-c198-11ee-b9fa-00163e0209e0"

},

"requestId": "2104256617068574769854766e1d8e",

"success": true,

"resCode": 200,

"resMessage": "success",

"code": "0",

"request_id": "2141214d17068574773376086"

}

  


  


**Step5（前端准备工作）：**

  


  


**前端通过URL需要拼接参数：**

**工具名称**| **参数字段**|  参数类型| 参数示例| 参数含义|   
|   
|   
|   
|   
  
---|---|---|---|---|---|---|---|---|---  
卖点图| productImageUrl | string|   
| 商品图片链接|   
|   
|   
|   
|   
  
sellingPointExtractionRequest| {|  "productCategory": [],|  "productTitle": "",|  "productDescription": "",|  "productAttributes":""|  }| Object|   
|   
  
apiHost| string| 'ae' | 开放平台代码, | 代表AE开放平台|   
|   
|   
|   
|   
  
场景图| url | string|   
| 商品图片链接|   
|   
|   
|   
|   
  
apiHost| string| 'ae' | 开放平台代码,| 代表AE开放平台|   
|   
|   
|   
|   
  
productTitle| string| 'camera'|   
|   
|   
|   
|   
|   
|   
  
productCategoryNames| List<string>| ['home','bathroom']|   
|   
|   
|   
|   
|   
|   
  
  
  


  


**场景图入参及拼接示例**

场景图路由

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

'https://aidc-ai.com/editor/index.html/#/scene'

  


  


场景图入参

**参数含义**| **参数名称**| **参数类型**| **是否必传**| **说明**  
---|---|---|---|---  
url| 商品图url| String| 是|   
  
apiHost| 调用api的网关| String| 是|   
  
productTitle| 商品标题| String| 是|   
  
productCategoryNames| 商品类目名称| List<String>| 是|   
  
  
场景图拼接示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// 场景图参数

const sceneParam = {

url: "https://nhci-aigc.oss-cn-zhangjiakou.aliyuncs.com/ppc-records/dev_results/Mt2PGS4CmQ_layout.png?OSSAccessKeyId=LTAI5tCv9DpB7gYic1oGsAyv&Expires=4910584301&Signature=mknYqU8RgQO2jpLWlzxuli0hWG8=",

apiHost: 'ae',

productCategory: ["Home & Garden"],

productTitle:"camera"

};

// 处理为可拼接字符串

const payloadString = encodeURIComponent(JSON.stringify(sceneParam));

  


// 工具页面地址

const sceneURL = 'https://aidc-ai.com/editor/index.html/#/scene';

  


// 拼接成最终链接

const iframeURL = `${sceneURL}?payload=${payloadString}`;

  


payloadString字段名需与服务端提供的的页面接口字段名一致

  


  


  


**卖点图入参及拼接示例**

卖点图路由

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

'https://aidc-ai.com/editor/index.html/#/banner'

  


卖点图入参

**参数含义**| **参数名称**| **参数类型**| **是否必传**| **说明**  
---|---|---|---|---  
productImageUrl| 商品图url| String| 是|   
  
apiHost| 调用api的网关| String| 是|   
  
sellingPointExtractionRequest| 卖点生成所需入参| SellingPointExtractionRequest|   
|   
  
  
|   
|   
|   
|   
  
productCategory| 商品类目| List<String>| 是|   
  
productTitle| 商品标题| String| 是|   
  
productDescription| 商品相信描述| String| 否 （详描和属性二选一必填）| 长度限制在4096个token以内。商品详描和商品核心参数二选一必填  
productAttributes| 商品核心属性| String| 否（详描和属性二选一必填）| 多个核心参数，请用逗号分割：Key1：Value1，Key2：Value2，Key3：Value3。长度限制在4096个token以内。商品详描和商品核心参数二选一必填  
  
  


卖点图示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// banner参数

const bannerParam = {

"apiHost":"ae",

"productImageUrl": "https://piccopilot.oss-accelerate.aliyuncs.com/daily/compose/9227eba1-84fd-41b1-b598-63992a8bcacf.png?Expires=2018329037&OSSAccessKeyId=LTAI5t8wTopfofNtRDRrpsJY&Signature=NDZCqF1xULoN51A%2BgPHaROvVoTs%3D",

"sellingPointExtractionRequest": {

"productCategory": [

"Home & Garden"

],

"productTitle": "For Car 500ML 9H Hardness Car Detailing Ceramic Coating Car Products Car Accessories Nano Glass Voiture Plastic Restorer Tools",

"productDescription": "SpecificationProduct Name: Paint Crystal PlatingCapacity: 500mlMaterial: siliconStatus: Liquid hand sprayCuring speed: instant film formationConstruction method: one spray and one wipeScope of use: universal for all carsNotice1. Photos was been shoot based on real products and a professional camera, due to the light and the screen display being different, there will be a certain color, which can not be avoided, it is not a quality problem.2. Due to the personal measurement technique being different and the elastic fabric of the material/There may be a 1-inch error the physical, Please choose the size accordingly",

"productAttributes":"Key1:Value1,Key2:Value2,Key3:Value3"

}

}

// 处理为可拼接字符串

const payloadString = encodeURIComponent(JSON.stringify(bannerParam));

  


// 工具页面地址

const bannerURL = 'https://aidc-ai.com/editor/index.html/#/banner';

  


// 拼接成最终链接

const iframeURL = `${bannerURL}?payload=${payloadString}`;

  


payloadString字段名需与服务端提供的的页面接口字段名一致

  


  


**衣生模特入参及拼接示例**

衣生模特路由

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

'https://aidc-ai.com/editor/index.html/#/clothes'

  


衣生模特入参

参数含义| 参数名称| 参数类型| 是否必传| 说明  
---|---|---|---|---  
url| 模特图url| String| 是|   
  
apiHost| 调用api的网关| String| 是|   
  
  
  


衣生模特拼接示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// 场景图参数

const sceneParam = {

url: "https://img.alicdn.com/imgextra/i3/O1CN01pDHDHn1rGE3Qfc9Ev_!!6000000005603-0-tps-750-1000.jpg",

apiHost: 'ae',

};

// 处理为可拼接字符串

const payloadString = encodeURIComponent(JSON.stringify(sceneParam));

  


// 工具页面地址

const sceneURL = 'https://aidc-ai.com/editor/index.html/#/clothes';

  


// 拼接成最终链接

const iframeURL = `${sceneURL}?payload=${payloadString}`;

  


payloadString字段名需与服务端提供的的页面接口字段名一致

  


  


**图片翻译入参及拼接示例**

图片翻译路由

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

'https://aidc-ai.com/editor/index.html/#/translate'

  


图片翻译入参（一）

参数含义| 参数名称| 参数类型  
---|---|---  
imageUrl| 翻译图imageUrl| String  
apiHost| 调用api的网关| String  
sourceLanguage| 源语言| String  
targetLanguage| 目标语言| String  
translatingTextInTheProduct| 是否翻译主体| Boolean  
  
  


图片翻译页面示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// 图片翻译参数（一）

const translateParam = {

apiHost: 'ae',

imageUrl: "https://img.alicdn.com/imgextra/i3/O1CN01F84hLR29Futc7Oshz_!!6000000008039-0-tps-750-1000.jpg",

sourceLanguage: 'zh',

targetLanguage: 'en',

translatingTextInTheProduct: true,

};

// 处理为可拼接字符串

const payloadString = encodeURIComponent(JSON.stringify(translateParam));

  


// 工具页面地址

const sceneURL = 'https://aidc-ai.com/editor/index.html/#/translate';

  


// 拼接成最终链接

const iframeURL = `${sceneURL}?payload=${payloadString}`;

  


  


图片翻译入参（二）

参数含义| 参数名称| 参数类型  
---|---|---  
apiHost| 调用api的网关| String  
imageEditorId| 已经生成过的查询图片翻译结果的imageEditorId| String  
  
  


图片翻译页面示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// 图片翻译参数（二）

const translateParam = {

apiHost: 'ae',

imageEditorId: '9b9acf6a-c0d4-11ee-9344-00163e0209e0',

};

// 处理为可拼接字符串

const payloadString = encodeURIComponent(JSON.stringify(translateParam));

  


// 工具页面地址

const sceneURL = 'https://aidc-ai.com/editor/index.html/#/translate';

  


// 拼接成最终链接

const iframeURL = `${sceneURL}?payload=${payloadString}`;

  


payloadString字段名需与服务端提供的的页面接口字段名一致

  


  


**提供iframe静态页面**

静态页面逻辑形式不固定，下面一个卖点图+场景图的页面示例（thymeleaf为例）

  


  


**页面实现功能要求**

  


1确定调用环境，配置baseUrl，如示例第40行

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108027192__XqO7.png)

  


2确定调用的前端sdk，如示例代码的第97行

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108051703__eOWW.png)

  


3渲染iframe页面框

  


4调用加签接口，如下面代码66-72行，"/mock/signature"为服务端示例提供的接口路径

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108080190__awHo.png)

  


  


  


**获取结果**

  


**通过监听页面 message 事件，获取工具返回的数据**

  


**卖点图数据结果示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

biz: "nhci-banner",

action: "submit",

data: [

{url: "http://xxx.yyy.png"},

{url: "http://xxx.zzz.png"},

]

}

  


**场景图数据结果示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

biz: "nhci-scene",

action: "submit",

data: [

{url: "http://xxx.yyy.png", choosed: false},

{url: "http://xxx.zzz.png", choosed: true},

]

}

  


**衣生模特数据结果示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

biz: "nhci-model",

action: "submit",

data: [

{url: "http://xxx.yyy.png"},

{url: "http://xxx.zzz.png"},

]

}

  


**图片翻译数据结果示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

biz: "nhci-model",

action: "submit",

data: [

{url: "http://xxx.yyy.png"},

{url: "http://xxx.zzz.png"},

]

}

  


  


**页面代码示例**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

<html lang="en">

<head>

<meta charset="UTF-8" />

<meta name="viewport" content="width=device-width, initial-scale=1.0" />

<title>iframe</title>

<style>

html {

width: 100vw;

height: 100vh;

}

body {

padding: 0px;

margin: 0px;

width: 100%;

height: 100%;

display: flex;

align-items: center;

justify-content: center;

flex-direction: column;

}

#myiframe {

border: 1px solid black;

width: 90%;

height: 90%;

}

.controller {

width: 90%;

height: 6%;

}

.translatebox {

width: 320px;

height: 150px;

background: #f8f8f8;

position: absolute;

top: 45%;

left: 45%;

z-index: 999;

display: none;

}

</style>

</head>

<body>

<!-- <iframe

src="https://aidc-ai.com/editor/index.html/#/banner?payload=%7B%22apiHost%22%3A%22aib%22%2C%22productImageUrl%22%3A%22https%3A%2F%2Fpiccopilot.oss-accelerate.aliyuncs.com%2Fdaily%2Fcompose%2F9227eba1-84fd-41b1-b598-63992a8bcacf.png%3FExpires%3D2018329037%26OSSAccessKeyId%3DLTAI5t8wTopfofNtRDRrpsJY%26Signature%3DNDZCqF1xULoN51A%252BgPHaROvVoTs%253D%22%2C%22sellingPointExtractionRequest%22%3A%7B%22productCategory%22%3A%5B%22Home%20%26%20Garden%22%5D%2C%22productTitle%22%3A%22For%20Car%20500ML%209H%20Hardness%20Car%20Detailing%20Ceramic%20Coating%20Car%20Products%20Car%20Accessories%20Nano%20Glass%20Voiture%20Plastic%20Restorer%20Tools%22%2C%22productDescription%22%3A%22SpecificationProduct%20Name%3A%20Paint%20Crystal%20PlatingCapacity%3A%20500mlMaterial%3A%20siliconStatus%3A%20Liquid%20hand%20sprayCuring%20speed%3A%20instant%20film%20formationConstruction%20method%3A%20one%20spray%20and%20one%20wipeScope%20of%20use%3A%20universal%20for%20all%20carsNotice1.%20Photos%20was%20been%20shoot%20based%20on%20real%20products%20and%20a%20professional%20camera%2C%20due%20to%20the%20light%20and%20the%20screen%20display%20being%20different%2C%20there%20will%20be%20a%20certain%20color%2C%20which%20can%20not%20be%20avoided%2C%20it%20is%20not%20a%20quality%20problem.2.%20Due%20to%20the%20personal%20measurement%20technique%20being%20different%20and%20the%20elastic%20fabric%20of%20the%20material%2FThere%20may%20be%20a%201-inch%20error%20the%20physical%2C%20Please%20choose%20the%20size%20accordingly.%22%7D%7D"

class="aidc-open-frame"

id="myiframe"

></iframe> \-->

<div class="controller">

<div class="translatebox">

<form action="">

图片路径：<input type="text" value="https://img.alicdn.com/imgextra/i3/O1CN01F84hLR29Futc7Oshz_!!6000000008039-0-tps-750-1000.jpg" id="langInput" /><br />

bizid:<input type="text" value="" id="bizid" /><br />

  


源语言：<input

type="radio"

id="slang1"

name="sourceLanguage"

value="zh"

onchange="getSourceLang()"

/>

<label for="slang1">中文</label>

<input type="radio" id="slang2" name="sourceLanguage" value="en" onchange="getSourceLang()" />

<label for="slang2">英语</label><br />

  


目标语言：<input

type="radio"

id="tlang1"

name="targetLanguage"

value="zh"

/>

<label for="tlang1">中文</label>

<input type="radio" id="tlang2" name="targetLanguage" value="en" onchange="getTargetLang()" />

<label for="tlang2">英语</label>

<input type="radio" id="tlang3" name="targetLanguage" value="pt" onchange="getTargetLang()" />

<label for="tlang3">葡萄牙语</label>

<input type="radio" id="tlang4" name="targetLanguage" value="es" onchange="getTargetLang()" />

<label for="tlang4">西班牙语</label>

<input type="radio" id="tlang5" name="targetLanguage" value="fr" onchange="getTargetLang()" />

<label for="tlang5">法语</label>

<input type="radio" id="tlang6" name="targetLanguage" value="ko" onchange="getTargetLang()" />

<label for="tlang6">韩语</label>

<input type="radio" id="tlang7" name="targetLanguage" value="ar" onchange="getTargetLang()" />

<label for="tlang7">阿拉伯语</label>

<input type="radio" id="tlang8" name="targetLanguage" value="tr" onchange="getTargetLang()" />

<label for="tlang8">土耳其语</label><br />

<button class="okBtn">确定</button>

</form>

</div>

<button id="myBtn">切换</button>

</div>

<script>

let iframeEle = null;

let type = "banner";

let baseUrl = "https://aidc-ai.com/editor/index.html/#/";

let selectsLang = 'zh';

let selecttLang = 'en';

  


function getSourceLang() {

var slang = document.getElementsByName("sourceLanguage");

for (var i = 0; i < slang.length; i++) {

if (slang[i].checked) {

selectsLang = slang[i].value;

break;

}

}

}

  


function getTargetLang() {

var tlang = document.getElementsByName("targetLanguage");

for (var i = 0; i < tlang.length; i++) {

if (tlang[i].checked) {

selecttLang = tlang[i].value;

break;

}

}

}

  


const okBtn = document.querySelector(".okBtn");

okBtn.onclick = handleLang;

  


function getPageUrl() {

if (type === "banner") {

const payloadString = encodeURIComponent(

JSON.stringify({

apiHost: "aibcn",

productImageUrl:

"https://piccopilot.oss-accelerate.aliyuncs.com/daily/compose/9227eba1-84fd-41b1-b598-63992a8bcacf.png?Expires=2018329037&OSSAccessKeyId=LTAI5t8wTopfofNtRDRrpsJY&Signature=NDZCqF1xULoN51A%2BgPHaROvVoTs%3D",

sellingPointExtractionRequest: {

productCategory : ["Home & Garden"],

productTitle:

"For Car 500ML 9H Hardness Car Detailing Ceramic Coating Car Products Car Accessories Nano Glass Voiture Plastic Restorer Tools",

productDescription:

"SpecificationProduct Name: Paint Crystal PlatingCapacity: 500mlMaterial: siliconStatus: Liquid hand sprayCuring speed: instant film formationConstruction method: one spray and one wipeScope of use: universal for all carsNotice1. Photos was been shoot based on real products and a professional camera, due to the light and the screen display being different, there will be a certain color, which can not be avoided, it is not a quality problem.2. Due to the personal measurement technique being different and the elastic fabric of the material/There may be a 1-inch error the physical, Please choose the size accordingly.",

},

}),

);

return `${baseUrl}banner?payload=${payloadString}`;

} else if (type === "scene") {

const payloadString = encodeURIComponent(

JSON.stringify({

apiHost: "aibcn",

url: "https://next-ubanner.oss-cn-beijing.aliyuncs.com/ALIWOOD_TEMPLATE/2020-06-03/test/data_plain.png",

}),

);

return `${baseUrl}scene?payload=${payloadString}`;

} else if (type === "clothes") {

const payloadString = encodeURIComponent(

JSON.stringify({

apiHost: "aibcn",

url: "https://img.alicdn.com/imgextra/i3/O1CN01pDHDHn1rGE3Qfc9Ev_!!6000000005603-0-tps-750-1000.jpg",

}),

);

return `${baseUrl}clothes?payload=${payloadString}`;

} else if(type === "translate"){

const langInput = document.getElementById('langInput').value;

const bizidInput = document.getElementById('bizid').value;

const payloadString = encodeURIComponent(

JSON.stringify({

apiHost: "aibcn",

imageUrl: langInput,

sourceLanguage: selectsLang,

targetLanguage: selecttLang,

translatingTextInTheProduct: true,

imageEditorId: bizidInput,

}),

);

return `${baseUrl}translate?payload=${payloadString}`;

}

}

function createIframe(src) {

if (iframeEle) {

document.body.removeChild(iframeEle);

}

iframeEle = document.createElement("iframe");

iframeEle.src = src;

iframeEle.className = "aidc-open-frame";

iframeEle.id = "myiframe";

iframeEle.frameborder = "0";

document.body.insertBefore(iframeEle, document.body.children[0]);

}

// open sdk 扩展配置

window.INTL_OP_FRAME_SDK_CONFIG = {

// API 映射，需要根据自己的后端api地址自行修改

apiMap: {

"/open/api/signature": "/mock/signature",

},

};

var translatebox = document.querySelector('.translatebox');

function handleLang(event) {

translatebox.style.display = "none";

type='translate';

createIframe(getPageUrl());

event.preventDefault();

}

  


createIframe(getPageUrl());

function handleswitch() {

if (type === "banner") {

type = "scene";

} else if (type === "scene") {

type = "clothes";

} else if (type === "clothes") {

type = "translate"

} else if (type === "translate")

{

type = "banner";

}

createIframe(getPageUrl());

}

const myBtn = document.getElementById("myBtn");

myBtn.onclick = handleswitch;

  


function handlemessage(list) {

alert("收到图片消息：" + JSON.stringify(list));

}

  


window.addEventListener("message", (ev) => {

console.log("---------------", ev.data);

const { data, action } = ev.data;

if (action === "submit") {

handlemessage(data);

}else if (action === "model") {

translatebox.style.display = "block";

}

});

</script>

<script src="https://g.alicdn.com/code/npm/@ali/intl-op-frame-sdk/0.1.0/main.min.js"></script>

</body>

<chatgpt-sidebar data-gpts-theme="light"></chatgpt-sidebar

><chatgpt-sidebar-popups data-gpts-theme="light"></chatgpt-sidebar-popups>

</html>

  


  


**调用流程**

  


  


**卖点图流程**

  


**step1：**

进入页面，已经传入商品图后，自动获得抠图后的商品图

ELEV![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108105279__9uhm.png)

  


  


  


**step2：**

选择模板分辨率，筛选模板，并挑选模板

SAL

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108119328__6pFB.png)

  


  


  


**step3：**

点击生成按钮，等待卖点图生成，进行扣费。

默认生成两张图，下面为缩略图

S![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108133677__7PB6.png)

  


  


  


**step4：**

生成完毕，可以点击缩略图，主编辑区为详情图，可以进行文本和位置的调整

EFF![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108153496__ZcUn.png)

  


若挪动商品实体或者重选模板，会触发卖点图生成，再次进行扣费。

挪动非商品主题或其他元素则不会扣费。

EFFO

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108168079__Rekr.png)

  


  


  


**step5：**

调整到合适的图片

点击采用并退出，将调用iframe.html的方法（具体方案需前端实现）返回url。

CAR

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108180796__ju15.png)

  


  


  


  


**场景图流程**

  


  


**step1：**

调整所需的画面比例和背景

背景

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108195530__lIMX.png)

  


  


  


**step2：**

选择预设场景或参考图

预设场景图不会渲染模拟效果，参考图则会渲染模拟效果

全部风格![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108209587__J8xs.png)

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108221584__YzbV.png)

  


  


  


**step3：**

选择所需的风格和类目

营销节

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108234576__DtyX.png)

  


  


  


**step4：**

点击生成，等待生图

场景图![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108247390__6XsS.png)

  


  


  


**step5：**

选择图片并点击保存并退出

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108258845__UgvN.png)

  


  


支持多次生成，并通过左右翻页的方式，选用多次生成的结果一并保存退出

0747G元47C元474元C74C元C元C74CCCCCC74

保存并退出

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108271895__BGkI.png)

  


  


  


  


**衣生模特流程**

  


  


**step1：**

点击编辑选区

衣生模![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108284645__yBNu.png)

  


点击保留按钮，选择需要保留的区域；点击去除按钮，去除多余的区域；

)已自动识别服装区域.点击保留选择保持不变的区域,点击去除取消选中的区域.

O清空选![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108297013__HdQD.png)

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108309418__KRSb.png)

  


选择完成后，点击完成选区

  


  


**step2：**

选择模特，模特图支持性别、年龄选区筛选

选![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108322057__0nGC.png)

  


  


  


**step3：**

点击生成，等待生图

衣生模![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108335880__MoP4.png)

  


  


  


**step4：**

选择图片并点击保存并退出

保存并退出

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108348415__oIw4.png)

  


支持多次生成，并通过左右翻页的方式，选用多次生成的结果一并保存退出

保存并退出

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108361895__AHOh.png)

  


  


  


  


  


**图片翻译流程**

  


  


**step1：**

进入页面，已经传入翻译图片后，自动获得翻译后的翻译图

DISASS![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108430293__9Jgp.png)

  


  


  


**step2:**

可以在这个下拉框中选择界面显示需要的语言

DISASS![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108503564__dKeL.png)

  


  


  


**step3：**

选择需要修改的文本，主编辑区为详情图，可以进行文本和位置的调整，右侧编辑区可以进行想要修改的样式

DISASSEM![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108543718__9atW.png)

  


  


  


**step4：**

调整到合适的图片

点击采纳并退出，将调用iframe.html的方法（具体方案需前端实现）返回编辑后的图片url和编辑之前的图片imageEditorId。

DISASSEMB![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1709108566189__9hmb.png)
