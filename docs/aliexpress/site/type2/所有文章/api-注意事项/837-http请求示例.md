# HTTP请求示例

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=837
- **Section**: 所有文章 / API 注意事项
- **docId**: 837
- **Author**: 钱冯婷
- **Last modified**: 2022-04-22 17:56:23
- **Views**: 1094

---

# **HTTP请求示例**

  


## 一、原平台迁移API

#### 以[aliexpress.logistics.redefining.getonlinelogisticsinfo](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsinfo&methodType=GET/POST) (获取线上发货物流订单信息)调用为例，具体步骤如下：

  


1.设置参数值

  


公共参数：

  * app_key = “12345678”
  * access_token = “test”
  * timestamp = “1517820392000”
  * sign_method = “sha256”



  


业务参数：

  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”



  


  


2.按ASCII顺序排序

  


  * access_token = “test”
  * app_key = “12345678”
  * international_logistics_id = “LP00038357949881”
  * logistics_status = “INIT”
  * sign_method = “sha256”
  * timestamp = “1517820392000”



  


  


3.拼接参数名与参数值
    
    
    access_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITsign_methodsha256timestamp1517820392000
    

  


  


4.添加API名称至拼接字符串开头
    
    
    aliexpress.logistics.redefining.getonlinelogisticsinfoaccess_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITsign_methodsha256timestamp1517820392000
    

  


  


5.生成签名

  


假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(aliexpress.logistics.redefining.getonlinelogisticsinfoaccess_tokentestapp_key12345678international_logistics_idLP00038357949881logistics_statusINITsign_methodsha256timestamp1517820392000))=4190D32361CFB9581350222F345CB77F3B19F0E31D162316848A2C1FFD5FAB4A
    

  


6.组装HTTP请求

  


将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/sync?method={api_path}&{query}。

如：
    
    
    http://api-sg.aliexpress.com/sync?method=aliexpress.logistics.redefining.getonlinelogisticsinfo&access_token=test&app_key=12345678&timestamp=1517820392000&sign_method=sha256& international_logistics_id=LP00038357949881&logistics_status=INIT&sign=4190D32361CFB9581350222F345CB77F3B19F0E31D162316848A2C1FFD5FAB4A
    

##   


##   


##   


## 二、新平台注册API

#### 以[/auth/token/create](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.26a24bd6anhbXd#/api?cid=3&path=/auth/token/create&methodType=GET/POST) (生成授权token)调用为例，具体步骤如下：

  


1.设置参数值

  


公共参数（该示例API不需要传入access_token）：

  * app_key = “12345678”
  * timestamp = “1517820392000”
  * sign_method = “sha256”



  


业务参数：

  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”



  


  


2.按ASCII顺序排序

  * app_key = “12345678”
  * code = “3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26”
  * sign_method = “sha256”
  * timestamp = “1517820392000”



  


  


3.拼接参数名与参数值
    
    
    app_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000
    

  


4.添加API名称至拼接字符串开头
    
    
    /auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000
    

  


5.生成签名

  


假设app的secret为helloworld，则签名结果为：
    
    
    hex(sha256(/auth/token/createapp_key12345678code3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26sign_methodsha256timestamp1517820392000))=4190D32361CFB9581350222F345CB77F3B19F0E31D162316848A2C1FFD5FAB4A
    

  


  


6.组装HTTP请求

  


将所有参数名和参数值采用utf-8进行URL编码（参数顺序可随意，但必须要包括签名参数），然后通过GET或POST（含byte[]类型参数）发起请求，拼接方式为：https://api-sg.aliexpress.com/rest{api_path}?{query}。

如：
    
    
    http://api-sg.aliexpress.com/rest/auth/token/create?app_key=12345678&code=3_500102_JxZ05Ux3cnnSSUm6dCxYg6Q26&timestamp=1517820392000&sign_method=sha256&sign=4190D32361CFB9581350222F345CB77F3B19F0E31D162316848A2C1FFD5FAB4A
    

  


﻿注意事项

  * 所有的请求和响应数据编码皆为utf-8格式，URL里的所有参数名和参数值请做URL编码。如果请求的Content-Type是application/x-www-form-urlencoded，则HTTP Body体里的所有参数值也做URL编码；如果是multipart/form-data格式，每个表单字段的参数值无需编码,但每个表单字段的charset部分需要指定为utf-8。
  * 参数名与参数值拼装起来的URL长度小于1024个字符时，可以用GET发起请求；参数类型含byte[]类型或拼装好的请求URL过长时，必须用POST发起请求。所有API都可以用POST发起请求。
  * 生成签名（sign）仅对未使用AE官方SDK进行API调用时需要操作，如使用了AE官方SDK，该步骤SDK会自动完成。
