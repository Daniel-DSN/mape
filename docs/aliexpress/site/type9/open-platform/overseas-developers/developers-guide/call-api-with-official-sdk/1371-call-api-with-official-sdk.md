# Call API with official SDK

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1371
- **Section**: Open Platform / Overseas Developers / Developer's Guide / Call API with official SDK
- **docId**: 1371
- **Author**: WB01077531
- **Last modified**: 2024-03-29 15:53:07
- **Views**: 8691

---

SDK is automatically generated for your application and includes functions like composing request, generating encryption, response interpretation, message monitoring, and other functions. Using SDK to invoke the APIs is simple and straightforward, and it is recommended to call API with official SDK.

## Environment requirements

  1. JAVA SDK requires Java SE/EE 1.5 or newer version
  2. .Net SDK requires .NET Framework 2.0 or newer version (Windows Phone platform not supported）
  3. PHP SDK requires PHP 5 or newer version
  4. Python requires Python 3.0 or newer version



## Downloading SDK

Before you can download SDK, you need to have registered as a developer and able to login to Aliexpress Open Platform. The downloaded SDK is associated with the application.

Take the following steps to download SDK for your application:

1\. Login Aliexpress Open Platform and open the **APP Console** page.

2\. Click **Manage** in the App list to open the **App Overview** page.

3\. In the **App Management** navigation panel, click **SDK Download**.

4\. Click the **Download** button to download the SDK for the specific programming language.

## Sample Code

Here are the sample code of officical SDK,please note:

  1. The service endpoint is : [https://api-sg.aliexpress.com](https://api-sg.aliexpress.com/)
  2. The protocol type needs to be filled in when executing the API call:
  3. If it is an migrated API from the original platform, select the top protocol (Protocol.Top).The api_path of this type API use "." as separator,such as: aliexpress.solution.product.edit.
  4. If it is an API newly registered on the new open platform (GOP), select the GOP protocol (Protocol.GOP).The api_path of this type API use "/" as separator,such as: /auth/token/create



For the specific protocol of an API, please refer to the sample code on each API page. Generally speaking, the stock APIs should select the top protocol.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public class SampleTest {

  


  


  


  


private IopClient iopClient;

private String token;

  


  


  


  


@Before

public void init() {

iopClient = new IopClientImpl("https://api-sg.aliexpress.com", "appkey", "secret");

token = "token";

}

  


  


  


  


@Test

public void testQuery() throws Exception {

IopRequest iopRequest = new IopRequest("aliexpress.photobank.redefining.queryphotobankimagebypaths");

iopRequest.setHttpMethod(Constants.METHOD_POST);

iopRequest.addApiParameter("paths", "a.jpg");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.TOP);

System.out.println(rsp.getBody());

}

  


  


  


  


@Test

public void testUpload() throws Exception {

IopRequest iopRequest = new IopRequest("aliexpress.image.redefining.uploadtempimage");

iopRequest.setHttpMethod(Constants.METHOD_POST);

iopRequest.addFileParameter("file_data", new FileItem("/Users/joey/a.png"));

iopRequest.addApiParameter("src_file_name", "testFile");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.TOP);

System.out.println(rsp.getBody());

}

  


  


  


  


@Test

public void testGopTraditionalApi() throws Exception {

IopRequest iopRequest = new IopRequest("/globalopen/api/get/a");

iopRequest.setHttpMethod(Constants.METHOD_GET);

iopRequest.addApiParameter("apiId", "1");

IopResponse rsp = iopClient.execute(iopRequest, Protocol.GOP);

System.out.println(rsp.getBody());

}

  


  


@Test

public void testGopRestfulApi() throws Exception {

IopRequest iopRequest = new IopRequest("/globalopen/api/getApiDsl/{region}/{env}/{apiId}");

iopRequest.setHttpMethod(Constants.METHOD_PUT);

iopRequest.addApiParameter("region", "global");

iopRequest.addApiParameter("env", "PRE");

iopRequest.addApiParameter("apiId", "1");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.REST_VND_2);

System.out.println(rsp.

---

## 中文原文

SDK is automatically generated for your application and includes functions like composing request, generating encryption, response interpretation, message monitoring, and other functions. Using SDK to invoke the APIs is simple and straightforward, and it is recommended to call API with official SDK.

## Environment requirements

  1. JAVA SDK requires Java SE/EE 1.5 or newer version
  2. .Net SDK requires .NET Framework 2.0 or newer version (Windows Phone platform not supported）
  3. PHP SDK requires PHP 5 or newer version
  4. Python requires Python 3.0 or newer version



## Downloading SDK

Before you can download SDK, you need to have registered as a developer and able to login to Aliexpress Open Platform. The downloaded SDK is associated with the application.

Take the following steps to download SDK for your application:

1\. Login Aliexpress Open Platform and open the **APP Console** page.

2\. Click **Manage** in the App list to open the **App Overview** page.

3\. In the **App Management** navigation panel, click **SDK Download**.

4\. Click the **Download** button to download the SDK for the specific programming language.

## Sample Code

Here are the sample code of officical SDK,please note:

  1. The service endpoint is : [https://api-sg.aliexpress.com](https://api-sg.aliexpress.com/)
  2. The protocol type needs to be filled in when executing the API call:
  3. If it is an migrated API from the original platform, select the top protocol (Protocol.Top).The api_path of this type API use "." as separator,such as: aliexpress.solution.product.edit.
  4. If it is an API newly registered on the new open platform (GOP), select the GOP protocol (Protocol.GOP).The api_path of this type API use "/" as separator,such as: /auth/token/create



For the specific protocol of an API, please refer to the sample code on each API page. Generally speaking, the stock APIs should select the top protocol.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public class SampleTest {

  


  


private IopClient iopClient;

private String token;

  


  


@Before

public void init() {

iopClient = new IopClientImpl("https://api-sg.aliexpress.com", "appkey", "secret");

token = "token";

}

  


  


@Test

public void testQuery() throws Exception {

IopRequest iopRequest = new IopRequest("aliexpress.photobank.redefining.queryphotobankimagebypaths");

iopRequest.setHttpMethod(Constants.METHOD_POST);

iopRequest.addApiParameter("paths", "a.jpg");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.TOP);

System.out.println(rsp.getBody());

}

  


  


@Test

public void testUpload() throws Exception {

IopRequest iopRequest = new IopRequest("aliexpress.image.redefining.uploadtempimage");

iopRequest.setHttpMethod(Constants.METHOD_POST);

iopRequest.addFileParameter("file_data", new FileItem("/Users/joey/a.png"));

iopRequest.addApiParameter("src_file_name", "testFile");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.TOP);

System.out.println(rsp.getBody());

}

  


  


@Test

public void testGopTraditionalApi() throws Exception {

IopRequest iopRequest = new IopRequest("/globalopen/api/get/a");

iopRequest.setHttpMethod(Constants.METHOD_GET);

iopRequest.addApiParameter("apiId", "1");

IopResponse rsp = iopClient.execute(iopRequest, Protocol.GOP);

System.out.println(rsp.getBody());

}

  


@Test

public void testGopRestfulApi() throws Exception {

IopRequest iopRequest = new IopRequest("/globalopen/api/getApiDsl/{region}/{env}/{apiId}");

iopRequest.setHttpMethod(Constants.METHOD_PUT);

iopRequest.addApiParameter("region", "global");

iopRequest.addApiParameter("env", "PRE");

iopRequest.addApiParameter("apiId", "1");

IopResponse rsp = iopClient.execute(iopRequest, token, Protocol.REST_VND_2);

System.out.println(rsp.getBody());
