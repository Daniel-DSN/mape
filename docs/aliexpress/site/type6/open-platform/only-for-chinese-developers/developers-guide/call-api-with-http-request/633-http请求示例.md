# HTTP请求示例

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=633
- **Section**: Open Platform / Only for Chinese developers / Developer's Guide / Call API with HTTP request
- **docId**: 633
- **Author**: 赵耀
- **Last modified**: 2023-02-24 15:56:29
- **Views**: 9823

---

## 一、原平台迁移API

#### 以[aliexpress.logistics.redefining.getonlinelogisticsinfo](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsinfo&methodType=GET/POST) (获取线上发货物流订单信息)调用为例，具体步骤如下：

**1.设置参数值**

公共参数：

  * app_key = “12345678”
  * access_token = “test”
  * timestamp = “1517820392000”
  * sign_method = “sha256”
  * simplify = “true”



业务参数：

  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”
  * method = “aliexpress.logistics.redefining.getonlinelogisticsinfo”



**2.按ASCII顺序排序**

  * access_token = “test”
  * app_key = “12345678”
  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”
  * method = “aliexpress.logistics.redefining.getonlinelogisticsinfo”
  * sign_method = “sha256”
  * simplify = “true”
  * timestamp = “1517820392000”



**3.拼接参数名与参数值**
    
    
    access_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITmethodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256simplifytruetimestamp1517820392000
    

**4.生成签名**

假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(access_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITmethodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256simplifytruetimestamp1517820392000))=D72D433988FC4727F39E123E3396F557C3E53DEC392C1992C77812579DAA7CD2 
    

**5.组装HTTP请求**

将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/sync?method={api_path}&{query}。如：
    
    
    http://api-sg.aliexpress.com/sync?method=aliexpress.logistics.redefining.getonlinelogisticsinfo&access_token=test&app_key=12345678&timestamp=1517820392000&sign_method=sha256&simplify=true&international_logistics_id=LP00038357949881&logistics_status=INIT&sign=D72D433988FC4727F39E123E3396F557C3E53DEC392C1992C77812579DAA7CD2
    

## 二、新平台注册API

#### 以[/auth/token/create](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=3&path=/auth/token/create&methodType=GET/POST) (生成授权token)调用为例，具体步骤如下：

**1.设置参数值**

公共参数（该示例API不需要传入access_token）：

  * app_key = “12345678”
  * timestamp = “1517820392000”
  * sign_method = “sha256”
  * simplify = “true”



业务参数：

  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”



**2.按ASCII顺序排序**

  * app_key = “12345678”
  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”
  * sign_method = “sha256”
  * simplify = “true”
  * timestamp = “1517820392000”



**3.拼接参数名与参数值**
    
    
    app_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000 
    

**4.添加API名称至拼接字符串开头**
    
    
    /auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000 
    

**5.生成签名**

假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000))=0B409A354C6FB222EE2C8095002ACDB2D30566151D1A2361AEE7D2627B9BCBEA
    

**6.组装HTTP请求**

将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/rest{api_path}?{query}。如：
    
    
    http://api-sg.aliexpress.com/rest/auth/token/create?app_key=12345678&code=3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26&timestamp=1517820392000&sign_method=sha256&simplify=true&sign=0B409A354C6FB222EE2C8095002ACDB2D30566151D1A2361AEE7D2627B9BCBEA 
    

**注意事项**

  * 所有的请求和响应数据编码皆为utf-8格式，URL里的所有参数名和参数值请做URL编码。如果请求的Content-Type是application/x-www-form-urlencoded，则HTTP Body体里的所有参数值也做URL编码；如果是multipart/form-data格式，每个表单字段的参数值无需编码,但每个表单字段的charset部分需要指定为utf-8。
  * 参数名与参数值拼装起来的URL长度小于1024个字符时，可以用GET发起请求；参数类型含byte[]类型或拼装好的请求URL过长时，必须用POST发起请求。所有API都可以用POST发起请求。
  * 生成签名（sign）仅对未使用AE官方SDK进行API调用时需要操作，如使用了AE官方SDK，该步骤SDK会自动完成。
  *

---

## 中文原文

## 一、原平台迁移API

#### 以[aliexpress.logistics.redefining.getonlinelogisticsinfo](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsinfo&methodType=GET/POST) (获取线上发货物流订单信息)调用为例，具体步骤如下：

**1.设置参数值**

公共参数：

  * app_key = “12345678”
  * access_token = “test”
  * timestamp = “1517820392000”
  * sign_method = “sha256”
  * simplify = “true”



业务参数：

  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”
  * method = “aliexpress.logistics.redefining.getonlinelogisticsinfo”



**2.按ASCII顺序排序**

  * access_token = “test”
  * app_key = “12345678”
  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”
  * method = “aliexpress.logistics.redefining.getonlinelogisticsinfo”
  * sign_method = “sha256”
  * simplify = “true”
  * timestamp = “1517820392000”



**3.拼接参数名与参数值**
    
    
    access_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITmethodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256simplifytruetimestamp1517820392000
    

**4.生成签名**

假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(access_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITmethodaliexpress.logistics.redefining.getonlinelogisticsinfosign_methodsha256simplifytruetimestamp1517820392000))=D72D433988FC4727F39E123E3396F557C3E53DEC392C1992C77812579DAA7CD2 
    

**5.组装HTTP请求**

将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/sync?method={api_path}&{query}。如：
    
    
    http://api-sg.aliexpress.com/sync?method=aliexpress.logistics.redefining.getonlinelogisticsinfo&access_token=test&app_key=12345678&timestamp=1517820392000&sign_method=sha256&simplify=true&international_logistics_id=LP00038357949881&logistics_status=INIT&sign=D72D433988FC4727F39E123E3396F557C3E53DEC392C1992C77812579DAA7CD2
    

## 二、新平台注册API

#### 以[/auth/token/create](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=3&path=/auth/token/create&methodType=GET/POST) (生成授权token)调用为例，具体步骤如下：

**1.设置参数值**

公共参数（该示例API不需要传入access_token）：

  * app_key = “12345678”
  * timestamp = “1517820392000”
  * sign_method = “sha256”
  * simplify = “true”



业务参数：

  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”



**2.按ASCII顺序排序**

  * app_key = “12345678”
  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”
  * sign_method = “sha256”
  * simplify = “true”
  * timestamp = “1517820392000”



**3.拼接参数名与参数值**
    
    
    app_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000 
    

**4.添加API名称至拼接字符串开头**
    
    
    /auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000 
    

**5.生成签名**

假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256simplifytruetimestamp1517820392000))=0B409A354C6FB222EE2C8095002ACDB2D30566151D1A2361AEE7D2627B9BCBEA
    

**6.组装HTTP请求**

将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/rest{api_path}?{query}。如：
    
    
    http://api-sg.aliexpress.com/rest/auth/token/create?app_key=12345678&code=3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26&timestamp=1517820392000&sign_method=sha256&simplify=true&sign=0B409A354C6FB222EE2C8095002ACDB2D30566151D1A2361AEE7D2627B9BCBEA 
    

**注意事项**

  * 所有的请求和响应数据编码皆为utf-8格式，URL里的所有参数名和参数值请做URL编码。如果请求的Content-Type是application/x-www-form-urlencoded，则HTTP Body体里的所有参数值也做URL编码；如果是multipart/form-data格式，每个表单字段的参数值无需编码,但每个表单字段的charset部分需要指定为utf-8。
  * 参数名与参数值拼装起来的URL长度小于1024个字符时，可以用GET发起请求；参数类型含byte[]类型或拼装好的请求URL过长时，必须用POST发起请求。所有API都可以用POST发起请求。
  * 生成签名（sign）仅对未使用AE官方SDK进行API调用时需要操作，如使用了AE官方SDK，该步骤SDK会自动完成。
