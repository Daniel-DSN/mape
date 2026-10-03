# Product  Api Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1806
- **Section**: Open Platform / Overseas Developers / AliExpress Direct Guide
- **docId**: 1806
- **Author**: WB01077531
- **Last modified**: 2025-04-03 15:31:10
- **Views**: 5665

---

## 术语表 Glossary

**Term**| **description**  
---|---  
Aliexpress Direct / Overseas Managed Service| a business type of AliExpress  
channelSellerId| each business type is like a channel, channelSellerId required because there may exist multiple business type of the same seller.  
  
## 一、业务背景及价值 Business Background and Value

海外托管项目自3月初上线以来，已经翻入了大量优质海外仓供给；通过3px的模式，充分利用商家仓配能力、结合AE平台运营能力，迅速打造了若干海外仓爆品，上线以来月增长均超过200pt，增速非常强劲。

5月起，热门赛事、活动将陆续上线，例如即将进入赛期的欧洲杯等，就有AE深度合作的身影；丰富的活动将为平台引入充沛的流量；海外托管作为平台升级履约和服务水平的重要新模式，将具备更强的转化能力，被赋予了极大的期望。随着产品功能趋于完善，平台将引入更多跨境头部大卖、进一步提升海外托管货品的丰富性，并打造更多知名爆品。随着大量商家加入，整体服务链路中会产生大量的需求和机会，平台希望ISV生态伙伴加入进来，实现API对接，携手完善“海外托管”各项功能，共同帮助商家提升运营效率，助力优质国货出海。

**海外托管招商手册：**<https://www.yuque.com/rongyaozhuozijian/kb/leb8zgd6gyzsgk4v>

Since its launch in early March, the Aliexpress Direct Project has incorporated a large amount of high-quality overseas warehouse supply. By utilizing the 3px model, which fully leverages merchants' warehousing and distribution capabilities combined with AE platform's operational capabilities, several overseas warehouse bestsellers have been quickly created. Since the launch, the monthly growth has exceeded 200 points, demonstrating a very strong growth rate.

Starting from May, popular events and activities will be launched one after another, such as the upcoming European Cup, where AE will be deeply involved. These rich events will bring abundant traffic to the platform. As an important new model for upgrading fulfillment and service levels, the Overseas Managed Service will have stronger conversion capabilities and is highly anticipated.

As product functionality becomes more complete, the platform will attract more top cross-border sellers, further enriching the variety of products in the managed warehouses and creating more famous bestsellers. With the influx of numerous merchants, there will be a large amount of demand and opportunities within the overall service chain. The platform hopes that ISV ecosystem partners will join in, achieve API integration, and work together to enhance various functions of the "Overseas Managed" service. This collaboration aims to help merchants improve operational efficiency and support the expansion of high-quality domestic products to international markets.

**Recruitment Manual：**<https://www.yuque.com/rongyaozhuozijian/kb/leb8zgd6gyzsgk4v>

## 二、API权限组 API Category Group

**海外托管商品相关AP包含在下面2个权限组中，需要ISV同时拥有2个权限组才能调用api接口。**

请先登录新开放平台： [https://openservice.aliexpress.com](https://openservice.aliexpress.com/)

1、AE-海外托管-商品 API 权限组

2、统一跨境商家工作台-商家基础

  


The APIs related to overseas managed products are included in the following two permission groups. ISVs need to have both permission groups to call the API interfaces.

Please refer to the open platform: [https://openservice.aliexpress.com](https://openservice.aliexpress.com/)

  1. AE-Aliexpress-Direct-Product
  2. CSP-Seller



  


## 三、账号与授权关系 Account and Authorization Relationship

### 1、账号授权关系 Account and Authorization

为保障海外托管服务下商家能够快速使用isv服务进行相关操作，平台于北京时间2023年1月10号开始会陆续发布相关AP!，有需求的ISV伙伴可以快速对接起来，避免商家使用受到影响。

若ISV服务仍在有效期内，AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺可使用同一个授权token，数据授权依据账号升级协议中数据授权条款。

AE商家升级或者新注册账号后，新购买ISV服务，可应用于AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺多个店铺，数据授权仍按原AE服务市场授权链路

  


To ensure that merchants under the overseas hosting service can quickly use ISV services for relevant operations, the platform will gradually release related APIs starting from January 10, 2023, Beijing time. ISV partners in need can quickly integrate to avoid affecting merchants' usage.

If the ISV service is still within its valid period, AE, CSP, Miravia, Full Hosting, AE-Aliexpress-Direct, Cross-border, and AE-Aliexpress-Direct Local Stores can use the same authorization token. Data authorization will follow the data authorization terms in the account upgrade agreement.

After upgrading or newly registering an AE merchant account and purchasing a new ISV service, it can be applied to multiple stores, including AE, CSP, Miravia, Full Hosting, Local-Service Cross-border, and AE-Aliexpress-Direct Local Stores. Data authorization will still follow the original AE service market authorization process.

### 2、查询有权限的渠道店铺id Query Authorized Channel Seller Ids

使用海外托管商品相关AP的前提是需要卖家账号是一个本地统一工作台的卖家，可以通过

global.seller.relation.query 接口查询当前卖家下面开通的店铺信息。如果结果为空则说明当前卖家不是跨境统一卖家，不能使用下面介绍的AP1。需要卖家完成跨境统一工作台的入驻之后才能开始使用下面的API。

GSP: <http://gsp.aliexpress.com/>

如果查询到卖家有AE海外托管的店铺信息，business_ type字段等于“LOCAL_SERVICE”的店铺对应的是AE海外托管店铺，就可以直接使用AE的授权token调用的海外托管商品发布相关接口。调用接口的时候需要主动传卖家渠道店铺的id和channel来选择操作哪个海外托管店铺。

1、获取商家账号列表：global.seller.relation.query

[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21387&path=global.seller.relation.query&methodType=GET](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21387&path=global.seller.relation.query&methodType=GET)

如果没有“LOCAL_SERVICE”标识，就无法调用下面的接口

  


The prerequisite for using the Overseas Managed Product-related APIs is that the seller's account must be a seller on the Unified Cross-border Workbench. You can query the current seller's opened shop information through the global.seller.relation.query interface. If the result is empty, it means that the current seller is not a unified cross-border seller and cannot use the APIs introduced below. The seller needs to complete registration on the Unified Cross-border Workbench before they can start using the following APIs.

GSP URL: http://gsp.aliexpress.com/

If you find that the seller has shop information for AE Overseas Managed Service, and the business_type field is equal to "LOCAL_SERVICE", it corresponds to an AE Overseas Managed shop. You can directly use the AE authorization token to call the related interfaces for publishing Overseas Managed products. When calling the interface, you need to proactively pass the ID and channel of the seller's channel shop to select which Overseas Managed shop to operate.

  1. query seller channel seller id list : global.seller.relation.query



  


If there is no "channel": "LOCAL_SERVICE" identifier, you will not be able to call the following interfaces.

## 四、海外托管商品列表 API list

### 1、AE海外托管商品API接口 Aliexpress-Direct-Product Domain API

这套API接口同时适用于海外托管**跨境/本地商家发品** ，接口内部会根据是跨境/本地商家身份并做相应平台及业务规则路由。详细参数信息点击各个API链接查看。

This set of API interfaces is applicable to **both** cross-border/local merchants for product publishing. The interface will internally route to the appropriate platform and business rules based on whether the merchant is cross-border or local. For detailed parameter information, click on each API link to view.

Introduction| API Path| API category| 是否新增接口 is New API for Aliexpress Direct| Note| API Link  
---|---|---|---|---|---  
1、获取商家账号列表query seller channel seller id list| [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21387&path=global.seller.relation.query&methodType=GET)| AE-全托管-商品CSP-Seller| NO| 已有接口Reuse existing interface.| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21387&path=global.seller.relation.query&methodType=GET  
2、获取指定类目下的子类目信息（可校验卖家权限）Retrieve Subcategory Information Under a Specified Category (Can Validate Seller Permissions)| [aliexpress.category.tree.list](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| AE-类目AE-Category&Attributes| NO| 已有接口Reuse existing interface.|   
  
3、根据发布类目id、父属性路径（可选）获取子属性信息，只返回有权限品牌Retrieve Sub-attribute Information Based on the Publishing Category ID and Parent Attribute Path (Optional), Only Returning Authorized Brands| [aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| AE-类目AE-Category&Attributes| NO| 已有接口Reuse existing interface.|   
  
4、海外托管店铺-查询单个商品详情LocalService Store - Query Product Details| [aliexpress.local.service.product.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 获取海外托管商品详情product detail|   
  
5、海外托管店铺-商品发布LocalService Store - Product Publish| [aliexpress.local.service.product.post](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 发布海外托管商品publish|   
  
6、海外托管店铺-商品编辑LocalService Store - Product Edit| [aliexpress.local.service.product.edit](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 编辑海外托管商品edit|   
  
7、海外托管店铺-商品上/下架LocalService Store - Product Onshelf/Offshelf| [aliexpress.local.service.product.status.update](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 仅返回接口调用结果，会进入审核流程，不会返回实际上下架是否成功状态Only returns the result of the API call; it will enter the review process and will not return the actual status of whether the listing or delisting was successful.| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST)  
8、海外托管店铺-编辑商品SKU供货价LocalService Store - Product Edit Supply Price| [aliexpress.local.service.product.prices.edit](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes|   
| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)  
9、海外托管店铺-商品列表查询LocalService Store - Product List Query| [aliexpress.local.service.products.list](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 含商品状态：正在销售、待上架、草稿箱、审核中、审核不通过、已下架；含商品下架原因、审核不通过原因Including product status: On Sale, Pending Listing, Draft, Under Review, Review Failed, De-listed;Including reasons for de-listing, reasons for review failure.| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)  
10、海外托管商品库存查询LocalService Store - Product Stock Query| [aliexpress.local.service.product.stocks.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| only warehouses with type = dropshipping can edit inventory|  [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST)  
11、海外托管商品库存编辑LocalService Store - Product Stock Edit| [aliexpress.local.service.product.stocks.update](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 编辑商家仓库存only warehouses with type = dropshipping can edit inventory| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST)  
  
## 五、AE海外托管商品发布流程 Product Publish Process

### 1、海外托管新发商品流程 Publish New Aliexpress Direct Product Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730876051486-bd45d3d8-9db5-4a6e-b380-07f6556a5430.jpeg)2、海外托管商品编辑流程 Edit Product Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730882614787-7a37208f-6dc1-4505-9d8a-c8432c1deca9.jpeg)3、海外托管商品编辑供货价流程 Edit Supply Price Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730883405685-e40a109e-85c5-4c85-8473-4b7d1e8fa8cf.jpeg)4、海外托管商品编辑库存流程 Edit stock

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730883680031-cf2577bb-9e2e-4d3c-877c-72896d140c98.jpeg)5、海外托管商品上下架流程 Onshelf / Offshelf

![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/23157086/1718954954878-360383c2-7f68-4f93-a7a9-8a5c9f11ec0b.jpeg)

## 六、本期新增商品接口详细清单 API detail info

This part aims to introduce API params, English version please refer to this link: 

https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.726b59b2obz1KT#/api?cid=3&path=/auth/token/security/create&methodType=GET/POST

### 海外托管店铺-商品发布Overseas Managed Store - Product Publishing

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管店铺-商品编辑 Overseas Hosting Store - Product Editing

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管店铺-查询单个商品详情Overseas Managed Store - Query Single Product Details

#### 接口说明API Documentation

  1. 查询海外托管商品详情，只支持海外托管店铺商品查询，其他业务商品会报错
  2. This API queries the details of overseas managed products and only supports querying products from overseas managed stores. Other business products will result in an error.



  


### 海外托管店铺-商品上下架Overseas Managed Store - Product Listing and Unlisting

#### 接口说明API Documentation

  1. 在海外托管店铺申请变更海外托管商品的上下架状态
  2. This API allows you to apply for changes to the listing status of overseas managed products in the overseas managed store.
  3.   




### 海外托管店铺-编辑商品SKU供货价Overseas Managed Store - Edit Product SKU Supply Price

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品
  2. This API is used to publish overseas managed products in the overseas managed store.



  


### 海外托管店铺-商品列表查询Overseas Managed Store - Product List Query

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管商品库存查询Inventory inquiry of overseas entrusted goods

#### 接口说明API Documentation

  1. 查询海外托管商品sku商家仓库存，只会返回商家仓dropshipping的库存数据
  2. This API is used to query the inventory of overseas managed product SKUs in the merchant warehouse. It will only return inventory data from the merchant warehouse with dropshipping.



  


### 海外托管商品库存编辑Overseas Managed Product Inventory Editing

#### 接口说明API Documentation

  1. 编辑海外托管sku商家仓库存，注意只支持商家仓dropshipping库存编辑，其他仓会报错
  2. 支持部分sku库存编辑
  3. ● This API is used to edit the inventory of overseas managed SKUs in the merchant warehouse. Please note that it only supports inventory editing for merchant warehouses with dropshipping; other warehouses will return an error.
  4. ● Partial SKU inventory editing is supported.
  5.   




## 七、其他复用的api支持海外托管店铺查询和编辑 Other APIs support querying and editing Aliexpress Direct product

以下6个API为原有AE的API，适用于海外托管场景，可以继续使用

  


The following 6 APIs are the original AE APIs, applicable to the Aliexpress Direct scenario, and can continue to be used.

说明 introduction| API路径 API path| API类目 API category  
---|---|---  
1、查询商品绑定的车型信息query carmodel info| aliexpress.carmodel.findListByProductid| AE-商品AE-Product Management  
2、批量更新商品绑定车型信息batch bind / unbind carmodel info to product| aliexpress.carmodel.update.product.carinfo| AE-商品AE-Product Management  
3、修改商品所引用的尺码模板get size chart template by type| aliexpress.postproduct.redefining.setsizechart| AE-商品AE-Product Management  
4、根据类目id获得适用的尺码表信息列表（不推荐使用）get size template by category id (not recommend to use this)| aliexpress.postproduct.redefining.getsizech artinfobycategoryid| AE-商品AE-Product Management  
5、获取叶子类目下尺码模版列表（推荐使用）get size template by category id(recommend)| aliexpress.offer.redefining.getsizetemplatesbycategoryid| AE-商品AE-Product Management  
6、查询类目下欧盟责任人列表query msr eu responsible person by category id| aliexpress.category.eu.responsible.persons.|ist| AE-类目AE-Category&Attributes  
7、查询运费模板list freight template| aliexpress.freight.redefining.listfreighttemplate| AE-运费AE-Freight (Shipment)  
  
以上6个api同样适用于海外托管业务，继续使用原有的api中的两个参数，用来支持AE场景下的多店铺经营，可以通过channel_ seller_id和channel来指定查询的ae海外托管店铺。如果不传，查询的就是原AE店铺的属性。

  


The above 6 APIs are also applicable to the overseas hosting business. Continue using the two parameters from the original APIs to support multi-store operations under the AE scenario. You can specify the AE overseas hosted store to query through channel_seller_id and channel. If not provided, the query will return the attributes of the original AE store.

---

## 中文原文

## 术语表 Glossary

**Term**| **description**  
---|---  
Aliexpress Direct / Overseas Managed Service| a business type of AliExpress  
channelSellerId| each business type is like a channel, channelSellerId required because there may exist multiple business type of the same seller.  
  
## 一、业务背景及价值 Business Background and Value

海外托管项目自3月初上线以来，已经翻入了大量优质海外仓供给；通过3px的模式，充分利用商家仓配能力、结合AE平台运营能力，迅速打造了若干海外仓爆品，上线以来月增长均超过200pt，增速非常强劲。

5月起，热门赛事、活动将陆续上线，例如即将进入赛期的欧洲杯等，就有AE深度合作的身影；丰富的活动将为平台引入充沛的流量；海外托管作为平台升级履约和服务水平的重要新模式，将具备更强的转化能力，被赋予了极大的期望。随着产品功能趋于完善，平台将引入更多跨境头部大卖、进一步提升海外托管货品的丰富性，并打造更多知名爆品。随着大量商家加入，整体服务链路中会产生大量的需求和机会，平台希望ISV生态伙伴加入进来，实现API对接，携手完善“海外托管”各项功能，共同帮助商家提升运营效率，助力优质国货出海。

**海外托管招商手册：**<https://www.yuque.com/rongyaozhuozijian/kb/leb8zgd6gyzsgk4v>

Since its launch in early March, the Aliexpress Direct Project has incorporated a large amount of high-quality overseas warehouse supply. By utilizing the 3px model, which fully leverages merchants' warehousing and distribution capabilities combined with AE platform's operational capabilities, several overseas warehouse bestsellers have been quickly created. Since the launch, the monthly growth has exceeded 200 points, demonstrating a very strong growth rate.

Starting from May, popular events and activities will be launched one after another, such as the upcoming European Cup, where AE will be deeply involved. These rich events will bring abundant traffic to the platform. As an important new model for upgrading fulfillment and service levels, the Overseas Managed Service will have stronger conversion capabilities and is highly anticipated.

As product functionality becomes more complete, the platform will attract more top cross-border sellers, further enriching the variety of products in the managed warehouses and creating more famous bestsellers. With the influx of numerous merchants, there will be a large amount of demand and opportunities within the overall service chain. The platform hopes that ISV ecosystem partners will join in, achieve API integration, and work together to enhance various functions of the "Overseas Managed" service. This collaboration aims to help merchants improve operational efficiency and support the expansion of high-quality domestic products to international markets.

**Recruitment Manual：**<https://www.yuque.com/rongyaozhuozijian/kb/leb8zgd6gyzsgk4v>

## 二、API权限组 API Category Group

**海外托管商品相关AP包含在下面2个权限组中，需要ISV同时拥有2个权限组才能调用api接口。**

请先登录新开放平台： [https://openservice.aliexpress.com](https://openservice.aliexpress.com/)

1、AE-海外托管-商品 API 权限组

2、统一跨境商家工作台-商家基础

  


The APIs related to overseas managed products are included in the following two permission groups. ISVs need to have both permission groups to call the API interfaces.

Please refer to the open platform: [https://openservice.aliexpress.com](https://openservice.aliexpress.com/)

  1. AE-Aliexpress-Direct-Product
  2. CSP-Seller



  


## 三、账号与授权关系 Account and Authorization Relationship

### 1、账号授权关系 Account and Authorization

为保障海外托管服务下商家能够快速使用isv服务进行相关操作，平台于北京时间2023年1月10号开始会陆续发布相关AP!，有需求的ISV伙伴可以快速对接起来，避免商家使用受到影响。

若ISV服务仍在有效期内，AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺可使用同一个授权token，数据授权依据账号升级协议中数据授权条款。

AE商家升级或者新注册账号后，新购买ISV服务，可应用于AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺多个店铺，数据授权仍按原AE服务市场授权链路

  


To ensure that merchants under the overseas hosting service can quickly use ISV services for relevant operations, the platform will gradually release related APIs starting from January 10, 2023, Beijing time. ISV partners in need can quickly integrate to avoid affecting merchants' usage.

If the ISV service is still within its valid period, AE, CSP, Miravia, Full Hosting, AE-Aliexpress-Direct, Cross-border, and AE-Aliexpress-Direct Local Stores can use the same authorization token. Data authorization will follow the data authorization terms in the account upgrade agreement.

After upgrading or newly registering an AE merchant account and purchasing a new ISV service, it can be applied to multiple stores, including AE, CSP, Miravia, Full Hosting, Local-Service Cross-border, and AE-Aliexpress-Direct Local Stores. Data authorization will still follow the original AE service market authorization process.

### 2、查询有权限的渠道店铺id Query Authorized Channel Seller Ids

使用海外托管商品相关AP的前提是需要卖家账号是一个本地统一工作台的卖家，可以通过

global.seller.relation.query 接口查询当前卖家下面开通的店铺信息。如果结果为空则说明当前卖家不是跨境统一卖家，不能使用下面介绍的AP1。需要卖家完成跨境统一工作台的入驻之后才能开始使用下面的API。

GSP: <http://gsp.aliexpress.com/>

如果查询到卖家有AE海外托管的店铺信息，business_ type字段等于“LOCAL_SERVICE”的店铺对应的是AE海外托管店铺，就可以直接使用AE的授权token调用的海外托管商品发布相关接口。调用接口的时候需要主动传卖家渠道店铺的id和channel来选择操作哪个海外托管店铺。

1、获取商家账号列表：global.seller.relation.query

[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21387&path=global.seller.relation.query&methodType=GET](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21387&path=global.seller.relation.query&methodType=GET)

如果没有“LOCAL_SERVICE”标识，就无法调用下面的接口

  


The prerequisite for using the Overseas Managed Product-related APIs is that the seller's account must be a seller on the Unified Cross-border Workbench. You can query the current seller's opened shop information through the global.seller.relation.query interface. If the result is empty, it means that the current seller is not a unified cross-border seller and cannot use the APIs introduced below. The seller needs to complete registration on the Unified Cross-border Workbench before they can start using the following APIs.

GSP URL: http://gsp.aliexpress.com/

If you find that the seller has shop information for AE Overseas Managed Service, and the business_type field is equal to "LOCAL_SERVICE", it corresponds to an AE Overseas Managed shop. You can directly use the AE authorization token to call the related interfaces for publishing Overseas Managed products. When calling the interface, you need to proactively pass the ID and channel of the seller's channel shop to select which Overseas Managed shop to operate.

  1. query seller channel seller id list : global.seller.relation.query



  


If there is no "channel": "LOCAL_SERVICE" identifier, you will not be able to call the following interfaces.

## 四、海外托管商品列表 API list

### 1、AE海外托管商品API接口 Aliexpress-Direct-Product Domain API

这套API接口同时适用于海外托管**跨境/本地商家发品** ，接口内部会根据是跨境/本地商家身份并做相应平台及业务规则路由。详细参数信息点击各个API链接查看。

This set of API interfaces is applicable to **both** cross-border/local merchants for product publishing. The interface will internally route to the appropriate platform and business rules based on whether the merchant is cross-border or local. For detailed parameter information, click on each API link to view.

Introduction| API Path| API category| 是否新增接口 is New API for Aliexpress Direct| Note| API Link  
---|---|---|---|---|---  
1、获取商家账号列表query seller channel seller id list| [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21387&path=global.seller.relation.query&methodType=GET)| AE-全托管-商品CSP-Seller| NO| 已有接口Reuse existing interface.| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21387&path=global.seller.relation.query&methodType=GET  
2、获取指定类目下的子类目信息（可校验卖家权限）Retrieve Subcategory Information Under a Specified Category (Can Validate Seller Permissions)| [aliexpress.category.tree.list](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| AE-类目AE-Category&Attributes| NO| 已有接口Reuse existing interface.|   
  
3、根据发布类目id、父属性路径（可选）获取子属性信息，只返回有权限品牌Retrieve Sub-attribute Information Based on the Publishing Category ID and Parent Attribute Path (Optional), Only Returning Authorized Brands| [aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| AE-类目AE-Category&Attributes| NO| 已有接口Reuse existing interface.|   
  
4、海外托管店铺-查询单个商品详情LocalService Store - Query Product Details| [aliexpress.local.service.product.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 获取海外托管商品详情product detail|   
  
5、海外托管店铺-商品发布LocalService Store - Product Publish| [aliexpress.local.service.product.post](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 发布海外托管商品publish|   
  
6、海外托管店铺-商品编辑LocalService Store - Product Edit| [aliexpress.local.service.product.edit](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 编辑海外托管商品edit|   
  
7、海外托管店铺-商品上/下架LocalService Store - Product Onshelf/Offshelf| [aliexpress.local.service.product.status.update](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 仅返回接口调用结果，会进入审核流程，不会返回实际上下架是否成功状态Only returns the result of the API call; it will enter the review process and will not return the actual status of whether the listing or delisting was successful.| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST)  
8、海外托管店铺-编辑商品SKU供货价LocalService Store - Product Edit Supply Price| [aliexpress.local.service.product.prices.edit](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes|   
| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)  
9、海外托管店铺-商品列表查询LocalService Store - Product List Query| [aliexpress.local.service.products.list](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 含商品状态：正在销售、待上架、草稿箱、审核中、审核不通过、已下架；含商品下架原因、审核不通过原因Including product status: On Sale, Pending Listing, Draft, Under Review, Review Failed, De-listed;Including reasons for de-listing, reasons for review failure.| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)  
10、海外托管商品库存查询LocalService Store - Product Stock Query| [aliexpress.local.service.product.stocks.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| only warehouses with type = dropshipping can edit inventory| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST)  
11、海外托管商品库存编辑LocalService Store - Product Stock Edit| [aliexpress.local.service.product.stocks.update](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.1e973b53lu4QgN#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST)| AE-海外托管-商品AE-Aliexpress-Direct-Product| Yes| 编辑商家仓库存only warehouses with type = dropshipping can edit inventory| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cEtKV9k#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST)  
  
## 五、AE海外托管商品发布流程 Product Publish Process

### 1、海外托管新发商品流程 Publish New Aliexpress Direct Product Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730876051486-bd45d3d8-9db5-4a6e-b380-07f6556a5430.jpeg)2、海外托管商品编辑流程 Edit Product Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730882614787-7a37208f-6dc1-4505-9d8a-c8432c1deca9.jpeg)3、海外托管商品编辑供货价流程 Edit Supply Price Process

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730883405685-e40a109e-85c5-4c85-8473-4b7d1e8fa8cf.jpeg)4、海外托管商品编辑库存流程 Edit stock

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/19656384/1730883680031-cf2577bb-9e2e-4d3c-877c-72896d140c98.jpeg)5、海外托管商品上下架流程 Onshelf / Offshelf

![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/23157086/1718954954878-360383c2-7f68-4f93-a7a9-8a5c9f11ec0b.jpeg)

## 六、本期新增商品接口详细清单 API detail info

This part aims to introduce API params, English version please refer to this link:

https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.726b59b2obz1KT#/api?cid=3&path=/auth/token/security/create&methodType=GET/POST

### 海外托管店铺-商品发布Overseas Managed Store - Product Publishing

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管店铺-商品编辑 Overseas Hosting Store - Product Editing

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管店铺-查询单个商品详情Overseas Managed Store - Query Single Product Details

#### 接口说明API Documentation

  1. 查询海外托管商品详情，只支持海外托管店铺商品查询，其他业务商品会报错
  2. This API queries the details of overseas managed products and only supports querying products from overseas managed stores. Other business products will result in an error.



  


### 海外托管店铺-商品上下架Overseas Managed Store - Product Listing and Unlisting

#### 接口说明API Documentation

  1. 在海外托管店铺申请变更海外托管商品的上下架状态
  2. This API allows you to apply for changes to the listing status of overseas managed products in the overseas managed store.
  3.   




### 海外托管店铺-编辑商品SKU供货价Overseas Managed Store - Edit Product SKU Supply Price

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品
  2. This API is used to publish overseas managed products in the overseas managed store.



  


### 海外托管店铺-商品列表查询Overseas Managed Store - Product List Query

#### 接口说明API Documentation

  1. 在海外托管店铺发布海外托管商品Publish overseas managed products in overseas hosted stores.



  


### 海外托管商品库存查询Inventory inquiry of overseas entrusted goods

#### 接口说明API Documentation

  1. 查询海外托管商品sku商家仓库存，只会返回商家仓dropshipping的库存数据
  2. This API is used to query the inventory of overseas managed product SKUs in the merchant warehouse. It will only return inventory data from the merchant warehouse with dropshipping.



  


### 海外托管商品库存编辑Overseas Managed Product Inventory Editing

#### 接口说明API Documentation

  1. 编辑海外托管sku商家仓库存，注意只支持商家仓dropshipping库存编辑，其他仓会报错
  2. 支持部分sku库存编辑
  3. ● This API is used to edit the inventory of overseas managed SKUs in the merchant warehouse. Please note that it only supports inventory editing for merchant warehouses with dropshipping; other warehouses will return an error.
  4. ● Partial SKU inventory editing is supported.
  5.   




## 七、其他复用的api支持海外托管店铺查询和编辑 Other APIs support querying and editing Aliexpress Direct product

以下6个API为原有AE的API，适用于海外托管场景，可以继续使用

  


The following 6 APIs are the original AE APIs, applicable to the Aliexpress Direct scenario, and can continue to be used.

说明 introduction| API路径 API path| API类目 API category  
---|---|---  
1、查询商品绑定的车型信息query carmodel info| aliexpress.carmodel.findListByProductid| AE-商品AE-Product Management  
2、批量更新商品绑定车型信息batch bind / unbind carmodel info to product| aliexpress.carmodel.update.product.carinfo| AE-商品AE-Product Management  
3、修改商品所引用的尺码模板get size chart template by type| aliexpress.postproduct.redefining.setsizechart| AE-商品AE-Product Management  
4、根据类目id获得适用的尺码表信息列表（不推荐使用）get size template by category id (not recommend to use this)| aliexpress.postproduct.redefining.getsizech artinfobycategoryid| AE-商品AE-Product Management  
5、获取叶子类目下尺码模版列表（推荐使用）get size template by category id(recommend)| aliexpress.offer.redefining.getsizetemplatesbycategoryid| AE-商品AE-Product Management  
6、查询类目下欧盟责任人列表query msr eu responsible person by category id| aliexpress.category.eu.responsible.persons.|ist| AE-类目AE-Category&Attributes  
7、查询运费模板list freight template| aliexpress.freight.redefining.listfreighttemplate| AE-运费AE-Freight (Shipment)  
  
以上6个api同样适用于海外托管业务，继续使用原有的api中的两个参数，用来支持AE场景下的多店铺经营，可以通过channel_ seller_id和channel来指定查询的ae海外托管店铺。如果不传，查询的就是原AE店铺的属性。

  


The above 6 APIs are also applicable to the overseas hosting business. Continue using the two parameters from the original APIs to support multi-store operations under the AE scenario. You can specify the AE overseas hosted store to query through channel_seller_id and channel. If not provided, the query will return the attributes of the original AE store.
