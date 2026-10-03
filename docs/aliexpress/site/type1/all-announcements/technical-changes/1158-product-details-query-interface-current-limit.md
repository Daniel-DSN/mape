# Product details query interface current limit

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1158
- **Section**: All Announcements / Technical Changes
- **docId**: 1158
- **Author**: 才生
- **Last modified**: 2023-01-03 20:23:12
- **Views**: 4115

---

亲爱的全球速卖通服务商们：

  


为提供更稳定的商品api服务，现计划对AE商品详情查询接口进行商家级别的限流：同一商家下的商品详情查询api的qps上限为20，生效时间为1月10号。

限流api明细：

1、aliexpress.offer.product.query

2、aliexpress.postproduct.redefining.findaeproductbyid

  


当上述api的请求返回以下报错时，说明请求的并发量过大，请减少查询线程的数量。

{"errorCodeStr":"100025","errorMessage":"you had blocked by our platform,maybe you access platform so frequently,"success":false,"timeStamp":1672747565252,"wsValidNum":30}

  


2023年1月3日

全球速卖通商品服务

---

## 中文原文

亲爱的全球速卖通服务商们：

  


为提供更稳定的商品api服务，现计划对AE商品详情查询接口进行商家级别的限流：同一商家下的商品详情查询api的qps上限为20，生效时间为1月10号，分批逐渐下调。

限流api明细：

1、aliexpress.offer.product.query

2、aliexpress.postproduct.redefining.findaeproductbyid

  


当上述api的请求返回以下报错时，说明请求的并发量过大，请减少查询线程的数量。

{"errorCodeStr":"100025","errorMessage":"you had blocked by our platform,maybe you access platform so frequently,"success":false,"timeStamp":1672747565252,"wsValidNum":30}

  


2023年1月3日

全球速卖通商品服务
