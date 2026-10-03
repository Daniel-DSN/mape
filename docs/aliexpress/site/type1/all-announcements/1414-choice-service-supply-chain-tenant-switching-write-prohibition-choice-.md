# Choice Service Supply Chain Tenant Switching Write Prohibition (Choice Service JIT)

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1414
- **Section**: All Announcements
- **docId**: 1414
- **Author**: 才生
- **Last modified**: 2023-09-26 09:54:24
- **Views**: 7183

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、背景

为了快速满足半托管的jit和仓发模式兼容和数据隔离，需要对半托管的API进行兼容升级，本次升级对老租户上的数据进行迁移，把采购单挂到新的租户上，并对供应商数据进行迁移，供应商的id（supplier_id）会改变。其余订单信息数据是完全平迁。**已经接入老租户的isv伙伴可以不用改造，平台会做新旧租户映射。对于还没有接入半托管的isv伙伴，可以直接接入新租户来查询半托管采购单信息。**

  


为了做到系统升级过程平稳过渡，不产生脏数据，需要在系统升级期间对API和web后台禁写。平台会发公告通知半托管商家，请isv伙伴知悉。

  


**禁写时间为：本周一(9.18)到本周五(9.22)每晚20:00-24:00进行系统升级，届时对 JIT备货、商品发布、绑定货品 会进行禁止操作。**

  


  


#  二、ISV相关改动点

  


## 1、新增租户（兼容）

新增半托管租户（7668000），并对老的租户biz_type 进行兼容，biz_type 传老的租户（288000） 或新的租户都可以查询到半托管的采购单。

##   


## 2、接口兼容升级

序号| API名称| path| url| 入参修改| 出参修改|   
|   
|   
  
---|---|---|---|---|---|---|---|---  
1| 采购单分页查询| aliexpress.ascp.po.pageQuery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.pageQuery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.pageQuery&methodType=GET/POST)| biz_type：新增枚举值（7668000），对老参数（288000）进行自动映射| supplier_id | 供应商id 需要做数据迁移，迁移之后供应商的id会改变，其他数据不变|   
|   
  
2| 采购单确认| aliexpress.ascp.po.confirmPurchaseOrder| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.confirmPurchaseOrder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.confirmPurchaseOrder&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
3| 创建揽收单| aliexpress.ascp.po.createPickupOrder| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupOrder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupOrder&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
4| 查询揽收单| aliexpress.ascp.po.queryPickupOrder| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.queryPickupOrder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.queryPickupOrder&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
5| 取消揽收单| aliexpress.ascp.po.cancelPickupOrder| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.cancelPickupOrder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.cancelPickupOrder&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
6| 批量填写自行发货信息| aliexpress.ascp.po.selfdelivery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.selfdelivery&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.selfdelivery&methodType=POST)| 同上| 无改动|   
|   
|   
  
7| 查看自寄（送）单| aliexpress.ascp.po.querysSelfdelivery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.querysSelfdelivery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.querysSelfdelivery&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
8| 修改自寄（送）单信息| aliexpress.ascp.po.updateSelfdelivery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.updateSelfdelivery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.updateSelfdelivery&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
9| 取消自送单| aliexpress.ascp.po.cancelSelfDelivery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.cancelSelfDelivery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.cancelSelfDelivery&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
10| 打印箱唛| aliexpress.ascp.po.query.createShippingMarkPdf| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.query.createShippingMarkPdf&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.query.createShippingMarkPdf&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
11| 打印货品标签| aliexpress.ascp.po.createScItemBarcodePdf| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createScItemBarcodePdf&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createScItemBarcodePdf&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
12| 打印揽收面单| aliexpress.ascp.po.createPickupShippingMarkPdf| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupShippingMarkPdf&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupShippingMarkPdf&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
13| 打印自送面单| aliexpress.ascp.po.printSelfDeliveryMarkPdf| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.printSelfDeliveryMarkPdf&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.printSelfDeliveryMarkPdf&methodType=GET)| 同上| 无改动|   
|   
|   
  
14| AliExpress采购单明细查询API| aliexpress.ascp.po.item.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.po.item.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.po.item.query&methodType=GET/POST)| 同上| 无改动|   
|   
|   
  
  
  


接口入参的biz_type 新增一个枚举，对应纯半托管的业务类型。对于老的参数做兼容，传老的租户也可以查询到半托管的订单。

对于采购单分页查询API如果传新的biz_type，会返回新增的供应商id（supplier_id）。如果传旧的biz_type返回旧的供应商id（supplier_id）。

  


## 4、OpenAPI接口禁写

openAPI接口和web后台禁写依赖采购侧接口禁写， 平台禁写时间：**本周一(2023.9.18)到本周五(2023.9.22)每晚20:00-24:00进行系统升级，届时对 JIT备货、商品发布、绑定货品 会进行禁止操作。**
