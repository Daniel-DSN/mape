# 接口报错service-unavailable

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=839
- **Section**: 所有问题 / AE-其他问题
- **docId**: 839
- **Author**: 钱冯婷
- **Last modified**: 2022-04-24 15:03:23
- **Views**: 575

---

**service-unavailable问题**

  


调用速卖通API的时候如果遇到service-unavailable类型的错误（具体返回信息如下）
    
    
    code=15
    msg=Remote service error
    sub_code=isp.isp.<XXX>-service-unavailable
    sub_msg=isp.<XXX>-服务不可用
    

  


这里可能有两种情况

  1. session填错了
  2. 后台服务不可用，可以间隔一段时间后重试下看看
