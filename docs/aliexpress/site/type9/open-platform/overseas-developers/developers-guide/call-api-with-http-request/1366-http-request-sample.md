# HTTP request sample

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1366
- **Section**: Open Platform / Overseas Developers / Developer's Guide / Call API with HTTP request
- **docId**: 1366
- **Author**: WB01077531
- **Last modified**: 2024-03-29 15:48:48
- **Views**: 14082

---

## Case 1: Business Interfaces

Taking [aliexpress.solution.product.schema.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.schema.get&methodType=GET/POST)(get product schema) API call as example, the steps of assembling the HTTP request is as follows:

**Step 1. Populate parameters and values**

Common parameters:

  1. app_key = “123456”
  2. access_token = “test”
  3. timestamp = “1517820392000”
  4. sign_method = “sha256”



Business parameters:

  1. aliexpress_category_id = “200135143”
  2. method = “aliexpress.solution.product.schema.get”



**Step 2. Sort all parameters and values according to the parameter name in ASCII table**

  1. access_token = “test”
  2. aliexpress_category_id = “200135143”
  3. app_key = “123456”
  4. sign_method = “sha256”
  5. timestamp = “1517820392000”



**Step 3. Concatenate the sorted parameters and their values into a string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

access_tokentestaliexpress_category_id200135143app_key123456methodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256timestamp1517820392000

**Step 4. Generate signature**

Assuming that the App Secret is “helloworld”, the signature is:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

hex(sha256(access_tokentestaliexpress_category_id200135143app_key123456methodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256timestamp1517820392000))=F7F7926B67316C9D1E8E15F7E66940ED3059B1638C497D77973F30046EFB5BBB

**Step 5. Assemble HTTP request**

Encode all the parameters and values (with the “sign” parameter) using UTF-8 format (the order of parameters can be arbitrary).The splicing method is:https://api-sg.aliexpress.com/sync?method={api_path}&{query}.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

https://api-sg.aliexpress.com/sync?method=aliexpress.solution.product.schema.get&app_key=12345678&aliexpress_category_id=200135143&access_token=test&timestamp=1517820392000&sign_method=sha256&sign=F7F7926B67316C9D1E8E15F7E66940ED3059B1638C497D77973F30046EFB5BBB

## Case 2: System Interfaces

Taking [/auth/token/create](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.59143b53At3kjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST)(generate access_token) API call as example, the steps of assembling the HTTP request is as follows:

**Step 1. Populate parameters and values**

Common parameters:(access_token is not needed in this API)

  1. app_key = “12345678”
  2. timestamp = “1517820392000”
  3. sign_method = “sha256”



Business parameters:

  1. code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”



**Step 2. Sort all parameters and values according to the parameter name in ASCII table**

  1. app_key = “12345678”
  2. code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”
  3. sign_method = “sha256”
  4. timestamp = “1517820392000”



**Step 3. Concatenate the sorted parameters and their values into a string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

app_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000

**Step 4. Add the API name in front of the concatenated string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000

**Step 5. Generate signature**

Assuming that the App Secret is “helloworld”, the signature is:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

hex(sha256(/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000))=35607762342831B6A417A0DED84B79C05FEFBF116969C48AD6DC00279A9F4D81

**Step 6. Assemble HTTP request**

Encode all the parameters and values (with the “sign” parameter) using UTF-8 format (the order of parameters can be arbitrary).The splicing method is:https://api-sg.aliexpress.com/rest{api_path}?{query}.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

https://api-sg.aliexpress.com/rest/auth/token/create?app_key=12345678&code=3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26&timestamp=1517820392000&sign_method=sha256&sign=35607762342831B6A417A0DED84B79C05FEFBF116969C48AD6DC00279A9F4D81

**Step 7 java case**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public static void main(String[] args) throws Exception {

final String SIGN_METHOD = "sha256";

final String APP_KEY = "YOUR_APP_KEY";

final String APP_SECRET = "YOUR_APP_SECRET";

final String CODE = "YOUR_CODE";

final String API_NAME = "/auth/token/create";

  


  


long time = System.currentTimeMillis();

String timeStamp = Long.toString(time);

  


  


Map<String, String> params = new HashMap<String, String>();

params.put("app_key", APP_KEY);

params.put("timestamp", timeStamp);

params.put("sign_method", "sha256");

params.put("CODE", CODE);

params.put("simplify", "true");

String requestBody = null;

  


  


String sign = IopUtils.signApiRequest(API_NAME,params, requestBody, APP_SECRET, SIGN_METHOD);

params.put("sign",sign);

  


  


  


String url = "https://api-sg.aliexpress.com/rest" + API_NAME + "?";

for (String key : params.keySet()) {

url += "&" + key + "=" + URLEncoder.encode(params.get(key), "utf-8");

}

System.out.println(url);

String sendGet = HttpUtils.sendGet(url);

System.out.println("sendGet = " + s

  


Notes:

  1. All request and response data codes are in UTF-8 format.Please encode all parameter names and parameter values in the URL. And all parameter values in the HTTP body should also be encoded If the requested content type is application / x-www-form-urlencoded.If it is in multipart / form data format, the parameter value of each form field does not need to be encoded, but the charset part of each form field needs to be specified as UTF-8.
  2. When the length of the URL assembled by the parameter name and parameter value is less than 1024 characters, you can use method "GET" to initiate the request; If the parameter type contains byte [] type or the assembled request URL is too long, the request must be initiated by method "POST". All APIs can initiate requests using "POST".
  3. Only those who do not use the official AE SDK need to generate the signature for API calls.If the official AE SDK is used, the SDK will complete this step automatically.

---

## 中文原文

## Case 1: Business Interfaces

Taking [aliexpress.solution.product.schema.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.schema.get&methodType=GET/POST)(get product schema) API call as example, the steps of assembling the HTTP request is as follows:

**Step 1. Populate parameters and values**

Common parameters:

  1. app_key = “123456”
  2. access_token = “test”
  3. timestamp = “1517820392000”
  4. sign_method = “sha256”



Business parameters:

  1. aliexpress_category_id = “200135143”
  2. method = “aliexpress.solution.product.schema.get”



**Step 2. Sort all parameters and values according to the parameter name in ASCII table**

  1. access_token = “test”
  2. aliexpress_category_id = “200135143”
  3. app_key = “123456”
  4. sign_method = “sha256”
  5. timestamp = “1517820392000”



**Step 3. Concatenate the sorted parameters and their values into a string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

access_tokentestaliexpress_category_id200135143app_key123456methodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256timestamp1517820392000

**Step 4. Generate signature**

Assuming that the App Secret is “helloworld”, the signature is:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

hex(sha256(access_tokentestaliexpress_category_id200135143app_key123456methodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256timestamp1517820392000))=F7F7926B67316C9D1E8E15F7E66940ED3059B1638C497D77973F30046EFB5BBB

**Step 5. Assemble HTTP request**

Encode all the parameters and values (with the “sign” parameter) using UTF-8 format (the order of parameters can be arbitrary).The splicing method is:https://api-sg.aliexpress.com/sync?method={api_path}&{query}.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

https://api-sg.aliexpress.com/sync?method=aliexpress.solution.product.schema.get&app_key=12345678&aliexpress_category_id=200135143&access_token=test&timestamp=1517820392000&sign_method=sha256&sign=F7F7926B67316C9D1E8E15F7E66940ED3059B1638C497D77973F30046EFB5BBB

## Case 2: System Interfaces

Taking [/auth/token/create](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.59143b53At3kjr#/api?cid=3&path=/auth/token/create&methodType=GET/POST)(generate access_token) API call as example, the steps of assembling the HTTP request is as follows:

**Step 1. Populate parameters and values**

Common parameters:(access_token is not needed in this API)

  1. app_key = “12345678”
  2. timestamp = “1517820392000”
  3. sign_method = “sha256”



Business parameters:

  1. code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”



**Step 2. Sort all parameters and values according to the parameter name in ASCII table**

  1. app_key = “12345678”
  2. code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”
  3. sign_method = “sha256”
  4. timestamp = “1517820392000”



**Step 3. Concatenate the sorted parameters and their values into a string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

app_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000

**Step 4. Add the API name in front of the concatenated string**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000

**Step 5. Generate signature**

Assuming that the App Secret is “helloworld”, the signature is:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

hex(sha256(/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000))=35607762342831B6A417A0DED84B79C05FEFBF116969C48AD6DC00279A9F4D81

**Step 6. Assemble HTTP request**

Encode all the parameters and values (with the “sign” parameter) using UTF-8 format (the order of parameters can be arbitrary).The splicing method is:https://api-sg.aliexpress.com/rest{api_path}?{query}.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

https://api-sg.aliexpress.com/rest/auth/token/create?app_key=12345678&code=3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26&timestamp=1517820392000&sign_method=sha256&sign=35607762342831B6A417A0DED84B79C05FEFBF116969C48AD6DC00279A9F4D81

**Step 7 java case**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public static void main(String[] args) throws Exception {

final String SIGN_METHOD = "sha256";

final String APP_KEY = "YOUR_APP_KEY";

final String APP_SECRET = "YOUR_APP_SECRET";

final String CODE = "YOUR_CODE";

final String API_NAME = "/auth/token/create";

  


  


  


  


long time = System.currentTimeMillis();

String timeStamp = Long.toString(time);

  


  


  


  


Map<String, String> params = new HashMap<String, String>();

params.put("app_key", APP_KEY);

params.put("timestamp", timeStamp);

params.put("sign_method", "sha256");

params.put("CODE", CODE);

params.put("simplify", "true");

String requestBody = null;

  


  


  


  


String sign = IopUtils.signApiRequest(API_NAME,params, requestBody, APP_SECRET, SIGN_METHOD);

params.put("sign",sign);

  


  


  


  


  


  


String url = "https://api-sg.aliexpress.com/rest" \+ API_NAME + "?";

for (String key : params.keySet()) {

url += "&" \+ key + "=" \+ URLEncoder.encode(params.get(key), "utf-8");

}

System.out.println(url);

String sendGet = HttpUtils.sendGet(url);

System.out.println("sendGet

  


Notes:

  1. All request and response data codes are in UTF-8 format.Please encode all parameter names and parameter values in the URL. And all parameter values in the HTTP body should also be encoded If the requested content type is application / x-www-form-urlencoded.If it is in multipart / form data format, the parameter value of each form field does not need to be encoded, but the charset part of each form field needs to be specified as UTF-8.
  2. When the length of the URL assembled by the parameter name and parameter value is less than 1024 characters, you can use method "GET" to initiate the request; If the parameter type contains byte [] type or the assembled request URL is too long, the request must be initiated by method "POST". All APIs can initiate requests using "POST".
  3. Only those who do not use the official AE SDK need to generate the signature for API calls.If the official AE SDK is used, the SDK will complete this step automatically.
