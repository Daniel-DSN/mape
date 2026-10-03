# AE-Dropshipper API June Upgrades

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1317
- **Section**: All Announcements
- **docId**: 1317
- **Author**: 卓本
- **Last modified**: 2023-06-30 14:54:02
- **Views**: 3790

---

Dear developers, the following content is the guidance for upgrades of interfaces in the **[AE-Dropshipper]** category. All optimizations have been released on the open platform on June 29.

****

**Background**

Product selection is an important part of Dropshippers' operations. Dropshippers rely on obtaining accurate product information, logistics and freight calculations from AliExpress. In order to simplify the technical access process and enhance the quality of response information, AE has optimized multiple interfaces, including increasing the accuracy of products' price, inventory, logistics, etc. Also, new interfaces are introduced to assist Dropshippers in obtaining selected products from AliExpress. Detailed changes are as follows:

****

**Specific Changes**

**API 1: product info query for ds**

**API** ：aliexpress.ds.product.get

**Document:**[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.product.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.product.get&methodType=GET/POST)

**Changes** ： 

Response Parameters

  * Add '**sku_id** ': under the level of ‘ae_sku_property_dtos’; it can be used as input parameter of [sku_id] in [aliexpress.logistics.buyer.freight.calculate] (freight calculation interface)
  * Add '**sales_count** ': under the level of 'ae_item_base_info_dto'
  * Optimize the accuracy of price: '**offer_sale_price****'** is the sale price after discounts on the page; sku_price is the original price of the item on the page
  * Optimize the accuracy of inventory: '**sku_available_stock****'** is the number of available stocks on the page



**API 2: freight calculation and logistics service query**

**API** ：aliexpress.logistics.buyer.freight.calculate

**Document:**[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.logistics.buyer.freight.calculate&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.logistics.buyer.freight.calculate&methodType=GET/POST)

**Changes:**

Input Parameter:

  * Add '**sku_id** ': sku_id is only valid for the query of choice-marked products, which can be obtained through [aliexpress.ds.product.get] (product info query interface); it doesn't work for non-choice products, for which you can obtain related accurate information through inputting accurate 'price' 
  * '**price** ': optional, filling in the target price will get more accurate result. You can use the '**offer_sale_price** ' from the [aliexpress.ds.product.get] to be the 'price' here. The offer_sale_price is the sale price after discounts on the item page.



Response Parameters:

  * Add '**tracking_available** ': true or false, 'ture' means that the logistics information could be tracked after the order being placed.



****

**API 3: Recommended items query**

**API** ：aliexpress.ds.recommend.feed.get

**Document**[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.recommend.feed.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.recommend.feed.get&methodType=GET/POST)

**Changes** ：

It could be used without applying for the Affiliate permissions.

Input Parameter:

  * **New interface to query for '****category_id****'** : [aliexpress.ds.category.get], document can refer [https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.category.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.category.get&methodType=GET/POST)
  * **New interface to query for '****feed_name****'** : [aliexpress.ds.feedname.get], document can refer [https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.feedname.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.feedname.get&methodType=GET/POST)

---

## 中文原文

各位开发者，以下内容为**【****AE-Dropshipper】** 类目接口升级技术指引文档，所有优化已于6月29日发布上线开放平台。

****

**背景**

选品是Dropshipper重要经营环节，Dropshipper依赖从AE获取准确的商品信息、物流方式和运费计算，为了降低Dropshipper操作成本、提升返回信息质量，AE针对多个接口做了优化，以提升返回商品价格、库存、物流信息准确性，并新增接口辅助Dropshipper获取推荐商品，以下为详细优化点。

****

**具体改动项**

**API 1: 商品信息查询**

· **接口地址** ：aliexpress.ds.product.get

· **接口文档** ：[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.product.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.product.get&methodType=GET/POST)

· **改动点** ：

  * **新增返回sku id** ：'**sku_id** '，在‘ae_sku_property_dtos’层级下，可用于【aliexpress.logistics.buyer.freight.calculate】（运费计算接口）的【sku_id】入参
  * **新增返回模糊销量：** '**sales_count** '，在‘ae_item_base_info_dto’层级下
  * **优化价格准确性：** '**offer_sale_price** '**** 为页面售卖价；'**sku_price** '为页面划线价（商品原价）
  * **优化库存准确性：** '**sku_available_stock** '为页面可售库存数



**API 2: 运费模版查询**

· **接口地址** ：aliexpress.logistics.buyer.freight.calculate

· **接口文档** ：[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.logistics.buyer.freight.calculate&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.logistics.buyer.freight.calculate&methodType=GET/POST)

· **改动点** ：

  * **新增入参sku_id** ：'**sku_id** '，仅针对choice标识商品查询实际生效，可通过【aliexpress.ds.product.get】（商品信息查询接口）获取；非choice商品不生效，可用price约束获取准确值
  * '**price** '**入参** ：非必填，填入价格影响最终返回计算结果准确性，可使用【aliexpress.ds.product.get】出参的offer_sale_price，为商品实际售卖价
  * **新增返回物流信息是否可追踪判断** ：'**tracking_available****'** ，true代表可追踪



**API 3: 推荐商品获取接口**

· **接口地址** ：aliexpress.ds.recommend.feed.get

· **接口文档** ：[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.recommend.feed.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.recommend.feed.get&methodType=GET/POST)

· **改动点** ：

  * 支持非联盟用户查询
  * **入参category_id可通过接口获取** ：类目id，新增对应查询接口【aliexpress.ds.category.get】，文档地址：[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.category.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.category.get&methodType=GET/POST)
  * **入参feed_name可通过接口获取** ：feed name，新增对应查询接口【aliexpress.ds.feedname.get】，文档地址：[https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.feedname.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21038&path=aliexpress.ds.feedname.get&methodType=GET/POST)
