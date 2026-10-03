# AliExpress Self-operating Merchant Regional Operations - ISV Technical Manual

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2013
- **Section**: announcement
- **docId**: 2013
- **Author**: WB01077531
- **Last modified**: 2026-01-16 09:56:43
- **Views**: 4110

---

# 1、业务背景和价值

  1. 为提升平台履约时效及消费者体验，平台计划1月份启动**欧盟区域化运营** 。根据物流履约能力，划分为**三个区域** ，**仅发货 &到货在同区域范围内订单视为本地履约**，享受本地权益。（原欧盟发货国&到货国能力范围不变，但非本地履约无本地权益）
  2. 本地权益：
  3. 仅区域范围内订单准入Local+本地订单标（履约时效更快、服务更好的本地发货标志）
  4. 仅区域范围内商品可加入本地爆发日活动，进入活动后，平台将通过搜推流量聚合、平台优先补贴、自动进平台相关营销场景等多种方式，聚合速卖通站内外资源，**可在短时间内快速大量汇聚流量到爆品链接，有效拉动中标商品的销售和转化。**
  5. 对商家影响：
  6. 需要商家根据平台划定区域，设置多区域备货，以满足订单可同区域内发货的要求。同时平台提供商家多支点仓选项，建议商家备货到对应仓库。
  7. **需要商家在新发品时候，每个商品只能有一个发货地**



#  2、时间节奏

2.1、项目范围：欧洲本地pop

2.2、AE卖家工作台上线时间：2026/1/20

2.3、API上线时间：2026/1/20

2.4、ISV改动点及不改造对商家的具体影响：

  1. 2026/1/20开始，功能上线后，ISV发品若未传发货国家&发货仓&库存字段，会以卖家默认地址所属国家作为发货仓国家字段，并将对应库存存入默认dropshipping仓，如后续商家需要发其他国家商品需要再次用其他发货国及仓信息发布商品。
  2. 每个商品仅能选择一个发货国，可以选择同发货国下的多个仓，如果isv新发品时候商品包括了2个及以上发货国，平台会拦截商品发布并报错
  3. 功能上线后新发布的商品，未来编辑的时候也不可以增加额外发货国，且只能编辑商品当前发货国下的仓信息及库存信息。
  4. 如商家需要增加仓，可登陆工作台，【店铺-店铺设置-地址管理-商家仓管理】，模块维护仓信息。



  


2.6、平台区域化运营具体分区&权益信息

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1768527460249-f7b2aad7-882d-4c52-8862-3697ef4b8fcd.png)

# 3、API及改动点

## 3.1 API介绍

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  本地POP商品发布| aliexpress.solution.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| 新增发货仓国家、多仓库存字段（仓code及对应仓库存）示例："shipping_warehouse": "PL",  
"sku_info_list": [ { "price": "1.00", "inventory": 30, "sku_stock": true, "active": true, "id": "<none>", "ean_code": "11111111", "sku_code": "3123131312311", "currency_code": "PLN", "multi_warehouse": [ { "warehouse_code": "dropshipping", "quantity": 999 }, { "warehouse_code": "2711135006-WH-10050", "quantity": 999 } ] } ],  
**2**|  本地POP商品编辑| aliexpress.solution.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)| 新增发货仓国家、多仓库存字段新增仓归属发货仓国家校验  
**3**|  本地POP查询单个商品信息| aliexpress.solution.product.info.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST)| 新增发货仓国家字段  
**4**|  本地POP dropshipping仓库存编辑| aliexpress.solution.batch.product.inventory.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST)| 新增仓归属发货仓国家校验  
**5**|  本地POP多仓库存查询| aliexpress.solution.product.inventory.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.inventory.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.inventory.query&methodType=GET/POST)| 发货仓国家下仓过滤逻辑  
**6**|  本地POP多仓库存编辑| aliexpress.solution.product.multi.stock.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.multi.stock.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.multi.stock.update&methodType=GET/POST)| 新增仓归属发货仓国家校验  
  
  


**AliExpress Self-operating Merchant Regional Operations - ISV Technical Manual**

**1.Business Background and Value**

1.1 To improve platform fulfillment speed and enhance consumer experience, the platform plans to launch regionalized operations in the European Union (EU) in January. Based on logistics fulfillment capabilities, the EU will be divided into three regions. Only orders where both the shipping origin and delivery destination fall within the same region will be considered as local fulfillment and eligible for local benefits. (The original EU shipping and delivery country coverage remains unchanged; however, orders not fulfilling the local criteria will not qualify for local benefits.)

**1.2 Local Benefits:**

  1. Only orders within the same region are eligible for the "Local+" badge—a label indicating faster fulfillment and superior service for locally shipped orders.
  2. Only products within the designated region can participate in **super deal**. Once enrolled, the platform will aggregate resources both on and off AliExpress—including search and recommendation traffic consolidation, priority platform subsidies, and automatic inclusion in relevant marketing scenarios—to rapidly drive substantial traffic to featured product listings, effectively boosting sales and conversion for selected items.



**1.3 Impact on Merchants:**

  1. Merchants must stock inventory across multiple regions according to the platform’s defined regional boundaries to ensure orders can be fulfilled within the same region. The platform offers multi-node warehouse options, and merchants are encouraged to allocate inventory to the corresponding regional warehouses.
  2. When listing new products, merchants must designate only one shipping origin per product.



**2.Timeline**

2.1 Project Scope: **AliExpress Self-operating Merchant ，** Registered countries: Spain, France, Germany, Italy, and Poland

2.2 AE Seller Workbench Launch Date: January 20, 2026

2.3 API Launch Date: January 20, 2026 

2.4 ISV Modification Requirements and Specific Impacts on Merchants if Not Implemented:

  1. Starting from January 20, 2026, after the feature goes live, if an ISV does not provide the shipping country, warehouse, and inventory fields when listing a product, the system will automatically use the country of the seller’s default address as the shipping warehouse country and allocate the corresponding inventory to the default dropshipping warehouse. If the merchant later needs to ship products from another country, they must relist the product with the appropriate shipping country and warehouse information.
  2. Each product can be assigned only one shipping country. However, multiple warehouses within that same shipping country may be selected. If an ISV attempts to list a new product with two or more shipping countries, the platform will block the listing and return an error.
  3. For products listed after the feature launch, merchants will not be allowed to add additional shipping countries during future edits. They will only be able to modify warehouse and inventory information under the product’s currently designated shipping country.
  4. If merchants need to add new warehouses, they can do so via the Seller Workbench under: Store > Store Settings > Address Management > Merchant Warehouse Management, where they can maintain their warehouse information.



2.5 Specific Regional Segments and Local Benefits under the Platform's Regionalized Operations

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1768527433804-cba16e28-0f9d-4620-b8ec-1ca8b2bb83fd.png)

  1. API and Changes



  
| **API**| **path**| **url**|  Changes  
---|---|---|---|---  
**1**|   
Self-operating Merchant Product Listing| aliexpress.solution.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| Added shipping warehouse country and multi-warehouse inventory fields (warehouse code and corresponding inventory)Example:"shipping_warehouse": "PL",  
"sku_info_list": [ { "price": "1.00", "inventory": 30, "sku_stock": true, "active": true, "id": "<none>", "ean_code": "11111111", "sku_code": "3123131312311", "currency_code": "PLN", "multi_warehouse": [ { "warehouse_code": "dropshipping", "quantity": 999 }, { "warehouse_code": "2711135006-WH-10050", "quantity": 999 } ] } ]  
**2**|  Self-operating Merchant Product Editing| aliexpress.solution.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)|   
1、Added shipping warehouse country and multi-warehouse inventory fields2、Added validation to ensure warehouse belongs to the specified shipping warehouse country  
**3**|   
Self-operating Merchant Query Single Product Information| aliexpress.solution.product.info.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST)|   
Added shipping warehouse country field  
**4**|   
Self-operating Merchant Edit Dropshipping Warehouse Inventory| aliexpress.solution.batch.product.inventory.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST)|   
Added validation to ensure warehouse belongs to the specified shipping warehouse country  
  
  
**5**|   
Self-operating Merchant Query Multi-Warehouse Inventory  
  
| aliexpress.solution.product.inventory.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.inventory.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.inventory.query&methodType=GET/POST)|   
Implemented warehouse filtering logic based on the shipping warehouse country  
  
  
**6**|   
Self-operating Merchant Edit Multi-Warehouse Inventory| aliexpress.solution.product.multi.stock.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.multi.stock.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.multi.stock.update&methodType=GET/POST)|   
Added validation to ensure warehouse belongs to the specified shipping warehouse country

---

## 中文原文

本地自运营商家区域化运营-ISV技术手册
