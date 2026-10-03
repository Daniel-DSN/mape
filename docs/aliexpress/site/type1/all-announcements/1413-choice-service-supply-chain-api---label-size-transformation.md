# Choice Service Supply Chain API - Label Size Transformation

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1413
- **Section**: All Announcements
- **docId**: 1413
- **Author**: WB855413
- **Last modified**: 2023-09-14 17:50:44
- **Views**: 6489

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# **一、背景**

目前针对于标签上的合规，各目的国（如欧盟、美国及日韩等）在各个环节均有不同要求，若不合规，则将面临多种处罚。现全托管标签打印升级，以确保售卖商品为合规的打印基础信息标签及品类标签，“品类标签”包括消费认证类标识+非认证类标识。

  


全托管商品标签标识规则：<https://rule.aliexpress.com/rule-channels/37978884/136180418>

  


  


**二、影响范围**

**本次升级改造仅针对全托管商家，半托管商家不受影响** 。已经接入了全托管货品标签和打印箱唛API的ISV伙伴需要参与升级改造，下面的两个API会在 9月12日发布，新增 (60 * 30)的尺寸 和对应的标签信息变化，部分货品自动打印品类标签。

请接入全托管的isv伙伴们在9月26日之前升级完成两个接口，保障全托管商家可以正常打印货品标签和箱唛。**9月26日之后商家打印老的货品标签会报错，影响商家发货时效，请知悉。如有困难请联系我们**

  


  


**三、API改动点**

1、打印箱唛API仅新增一个60*30的尺寸，老的尺寸不下线。

2、**打印货品标签API，9月12日同时支持3个尺寸的打印，9月26日之后两个老的尺寸下线。**

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1694499937477__52yG.png)
