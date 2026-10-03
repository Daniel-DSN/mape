# AE 本地pop商品接口升级 Local self-operated merchants product interface upgrade

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1951
- **Section**: announcement
- **docId**: 1951
- **Author**: WB01077531
- **Last modified**: 2025-08-01 14:19:54
- **Views**: 1966

---

一、业务背景和价值 Business backgrounds and value

为提升商家发品体验，提升商品质量，进一步促进商家成交，平台近期针对商品域多功能做了整体升级，为保证商家可以使用到最新功能，以及避免因接口未升级导致的问题，需要ISV同步使用最新接口。

To enhance the product listing experience, improve product quality, and further facilitate merchant transactions, the platform has recently completed a comprehensive upgrade to multi-functional features in the product domain. To ensure merchants can access the latest functionalities and prevent issues arising from outdated interfaces, ISVs are required to synchronize with the updated API.

二、时间节奏 Tlimeline

1、项目范围：pop本地自运营商家德国、法国、波兰、意大利、西班牙

2、上线时间：德国、西班牙、意大利2025年7月31日WEB端已经全量。法国、波兰预计2025年8月30上线，希望ISV尽快完成改造并对接新接口。

3、其他注意事项：

存量ISV如未对接升级至最新API，将有以下两种情况

泛欧最新的商品发布能力不支持，例如自定义销售属性项，属性值，SKU维度可售，SKU描述属性等最新能力

商家在AE商家工作台和ISV工作台不能混用，即不能在AE工作台发布了自定义属性值的商品，但又使用ISV的工作台打开新发布的自定义属性值的商品，此时在ISV工作台将无法打开该新发商品（仅为无法打开编辑，不会因为ISV及工作台混用导致商品丢失，或者被删除，不影响历史信息的商品销售）

1\. Project Scope

Local self-operated merchants on the POP platform in Germany, France, Poland, Italy, and Spain.

2\. Launch Timeline

  1. **Germany, Spain, and Italy** : The **WEB end** has been **fully rolled out** as of **July 31, 2025**.
  2. **France and Poland** : Scheduled for **August 30, 2025**.



ISVs are urged to **complete the migration and integrate with the new API** as soon as possible.

3\. Additional Notes

If existing ISVs fail to upgrade to the latest API, the following issues will occur:

  1. New product listing capabilities in pan-European markets will not be supported, including:



Custom sales attribute items. Attribute values. SKU dimension availability. SKU description attributes.

  1. AE Workbench and ISV Workbench cannot be used interchangeably:



Merchants cannot publish products with custom attribute values via the AE Workbench and then edit them via the ISV Workbench. In such cases, the ISV Workbench will not open newly published products (only editing access is restricted. No data loss or deletion will occur due to mixed usage of AE/ISV workbenches, and historical product sales information remains unaffected.)

  


三、API及改动点 NEW API

API功能| API| 改造点  
---|---|---  
商品发布  
  
| [Product posting API](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| 商品主图数量由6张调整至8张商品标题字符长度由128调整为255字符发货期字段取消，新发默认7天，编辑后覆盖为7天新增发货优先级字段![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019727692-4af6d647-c959-4071-b5ca-aeca8d3e776b.png)商品信息新增字段：shippingPriority，值包括DBA和DBS，传入非DBS时默认为DBA，DBS需为白名单卖家，否则拦截。sku图：新增sku_image_list字段，灰度卖家支持最多传入8张sku图![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019802377-83b2e5b6-cce9-4de1-bb8d-5acb0e976321.png)sku可售不可售：新增active字段，代表sku是否可售。单个商品下不允许所有sku均不可售![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019839301-6cf86ac7-d3e1-4fac-91c1-c8c4375ab5a6.png)sku描述属性：新增sku销售描述属性字段，需从类目读取接口获取对应类型和pvid![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019881918-3f0f5b33-09e3-4afd-8a1b-8e500260d436.png)sku支持自定义销售属性和销售属性值：使用现有字段sku_attribute_name 和 sku_attribute_value![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019908173-71d2b9bb-b558-4e63-9bbb-245ca3356ea5.png)  
商品编辑  
| [Edit Product API](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)| 同发布  
查询商品  
| [Get Single Product Info](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST)| 商品主图最多可返回8张商品标题最长可返回255字符发货优先级字段，商品信息，shippingPriority返回sku图，sku_image_list，最多8张sku可售不可售状态，active字段sku描述属性（字段同发布接口）sku自定义销售属性（字段同发布接口）  
CPV查询接口  
| [Get child attributes of a post category's id](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 支持查询分国家 sku描述属性 ，仅泛欧国家生效  
  
  


API FUNCTION | API| NEW CHANGE  
---|---|---  
Product posting API| [Product posting API](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| The number of main product images has been adjusted from 6 to 8The character length of the product title has been adjusted from 128 to 255 charactersThe shipping period field has been cancelled. For new shipments, the default is 7 days. After editing, it will be overwritten to 7 daysA new shipping priority field has been added![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019727692-4af6d647-c959-4071-b5ca-aeca8d3e776b.png)The values include DBA and DBS. When non-DBS is passed in, it defaults to DBA. DBS must be a whitelist seller; otherwise, it will be blockedsku image list：A new "sku_image_list" field has been added, supporting the input of up to 8 sku images![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019802377-83b2e5b6-cce9-4de1-bb8d-5acb0e976321.png)sku active status：A new "active" field has been added to indicate whether the sku is available for sale. Not all SKUs are allowed to be unsalable under a single product![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019839301-6cf86ac7-d3e1-4fac-91c1-c8c4375ab5a6.png)sku description property：To add the sku description property field, the corresponding type and pvid need to be obtained from the category reading interface![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019881918-3f0f5b33-09e3-4afd-8a1b-8e500260d436.png)sku supports custom sales attributes and sales attribute values：Use the existing fields sku_attribute_name and sku_attribute_value![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1754019908173-71d2b9bb-b558-4e63-9bbb-245ca3356ea5.png)  
Edit Product API  
| [Edit Product API](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)| As same as Product posting API  
Get Single Product Info  
| [Get Single Product Info](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST)| 1、Up to 8 main images of the product can be returned2、The product title can return up to 255 characters at most3、A new shipping priority field has been added4、Return sku images, sku_image_list, up to 8 images5、The status of sku being available for sale or not, active field6、sku description property (fields are the same as those of product posting api)7、sku custom sale property (fields are the same as those of product posting api)  
Get child attributes of a post category's id| [Get child attributes of a post category's id](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cBbEvWl#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| Support querying sku description property by country category
