# 全半托管跨境仓发CPFR模式（一期）-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1995
- **Section**: All Announcements
- **docId**: 1995
- **Author**: WB01077531
- **Last modified**: 2026-02-27 17:29:21
- **Views**: 8409

---

全半托管跨境仓发CPFR模式（一期）-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

为进一步增加平台和商家之间的供应链信息协同，同时为了提升商家的接单备货效率，降低CPFR协作商家的周转资金成本，现平台计划对CPFR商家开放历史销量、货品标签等数据，同时开放isv字段接口，供商家写入商家自身仓内库存，打破商家和平台间的信息壁垒，最终实现平台&商家共同的供应链效率优化。 

基于以上背景现平台号召ISV伙伴们能够积极进行相关开发工作，以保障商家及时使用CPFR功能。

# 2、时间节奏

2.1、项目范围：全托管仓发、半托管仓发

2.2、AE卖家工作台上线时间：1217

2.3、ISV灰测逻辑：

常规：允许ISV自由测试，ISV可以选择对接或者不对接

2.4、API上线时间（ISV可以正式调用的时间）：1204

2.5、ISV不改造对商家的具体影响：

对全体商家的影响：商家无法通过isv对接到平台最新提供的货品标签、历史销量等数据

对CPFR商家的影响：商家无法将库存数据&商家内部sku关系通过isv写入给平台

**期望isv上线时间1231前**

#  3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

货品标签isv与退仓相关isv独立，与以下流程无关

商家sku编码和商家库存写入、建议接单量等仅开放CPFR协作商家，若商家对此有疑问，回复商家话术：

**“该字段仅面向与速卖通平台CPFR项目协作商家使用，若有合作意向，请联系速卖通平台供应链小二了解。”**

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/jpeg/21756395/1764579130819-94aeff27-fff8-408a-8068-1883c0ecf7b7.jpeg)

##  3.2API介绍

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  AliExpress货品编辑API| aliexpress.ascp.scitem.update| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.scitem.update&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.scitem.update&methodType=POST)| 1.新增支持外部ISV货品id字段更新。如果需要删除货品关联的ISV货品id字段，则将该字段置为""(空字符串)即可。  
2| 货品详情| aliexpress.ascp.item.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET)| 货品详情新增信息透出，包括货品属性、标签、生命周期 相关信息。获取方法与具体字段见接口契约。  
3| AE仓发备货单-分页查询货品| aliexpress.ascp.po.erp.pageQueryItem| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.erp.pageQueryItem&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.erp.pageQueryItem&methodType=GET/POST)| 全量货品明细维度新增如下信息： 1\. 品、品仓群维度7/14/30历史销量数据 2\. 是否CPFR商家针对CPFR商家，货品明细维度新增如下信息 3\. 是否开放销量预测 4\. 建议接单量  
4| 写入商家库存数据| aliexpress.ascp.cfpr.createSkuCodeInv| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=21022&path=aliexpress.ascp.cpfr.createSkuCodeInv&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=21022&path=aliexpress.ascp.cpfr.createSkuCodeInv&methodType=POST)| 本次新增，实时同步商家SKU编码维度的AE独享在仓可用库存/AE独享在途可用库存件数给平台用于备货协同，覆盖式更新  
5| 退仓单查询| aliexpress.ascp.ro.erp.pageQuery| https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.ro.erp.pageQuery&methodType=GET/POST| 寄付单据新增快递公司名称和快递单号列表  
6 | 销量计划指标查询| aliexpress.ascp.salesplan.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.salesplan.get](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.salesplan.get)| 根据货品查询7/14/30天销量预测数据  
7| 分页查询商家缺货仓预警sku信息| aliexpress.ascp.stock.plan.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.stock.plan.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.stock.plan.query&methodType=GET)| 支持使用商家仓SKU编码查询商家仓库存缺口  
8| 查询CPFR商家信息| com.aidc.supplier.facade.isv.cpfr.queryGroupMember| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=com.aidc.supplier.facade.isv.cpfr.queryGroupMember&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=com.aidc.supplier.facade.isv.cpfr.queryGroupMember&methodType=GET)| 0226新增，用以提供查询CPFR商家  
  
##   


## AE货品编辑API

下面红色字体为本次新增。

注意事项：

  1. 货品编辑API的supplier_sku_code字段写入、写入商家库存数据字段写入等字段仅支持CPFR合作商家
  2. 商家通过货品编辑API接口写入supplier_sku_code，字符长度限制64位，且不支持【中文】和【表情】（✅❌😄😭类似这些），写入时仅需写入仓发品/即将入仓货品对应的supplier_sku_code



### 路径

序号  
| API名称  
| path  
| url  
| 改动点  
  
---|---|---|---|---  
1  
| AliExpress货品编辑API| aliexpress.ascp.scitem.update| [文档中心](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.scitem.update&methodType=POST)| 新增支持外部ISV货品id字段更新。如果需要删除货品关联的ISV货品id字段，则将该字段置为""(空字符串)即可。限制： a. 当前已在平台玩仓发的货品背后的商家内部货品； b. 未来计划在平台玩仓发的货品背后的商家内部货品  
  
### 入参：

API参数名称  
| 参数类型  
| 必须  
| 中文描述  
  
---|---|---|---  
scitem_update_request| Object| 是| 货品编辑DTO，存在主子店铺关系时，请登录主店铺  
biz_type| Number| 是| 业务租户Id，AEG场景请填写288000，全托管填5110000，半托管填 7668000  
sc_item_id| Number| 是| 货品Id  
title| String| 否| 货品名称  
specification| String| 否| 货品规格  
is_hygroscopic| Boolean| 否| 是否易碎  
is_danger| Boolean| 否| 是否危险品  
length| Number| 否| 长  
width| Number| 否| 宽  
height| Number| 否| 高  
weight| Number| 否| 重  
GWeight| Number| 否| 毛重  
NWeight| Number| 否| 净重  
customs_unit_price| String| 否| 货品声明价值  
include_battery| String| 否| 是否含电池。1:无电池, 2:内置电池, 3:外置电池  
dangerous_type| String| 否| 危险品类型。枚举如下：air_embargo：航空禁运；is_knife：刀具等管制物品；contain_battery：包含电池；pressure_spray：压力喷雾；other：其他  
origin_box_package| Boolean| 是| 是否原箱  
feature| String| 否| 扩展字段, logisticsAttributes 必填。logisticsAttributes 可选值：{"0":"普货","1":"带电带磁","2":"纯电","3":"特货"}  
channel_user_id| Number| 否| 渠道卖家id（全托管必填）  
supplier_sku_code| String| 否| 商家SKU编码，长度限制要求不超过64个字符，不支持特殊字符集或中文  
delete_supplier_sku_code| Boolean| 否| 是否需要删除商家sku编码，如果这个值为true的时候，supplier_sku_code不需要填值，填了也不生效  
  
### 出参

**名称**| **类型**| **描述**  
---|---|---  
success| Boolean| 货品编辑是否成功  
request_no| String| 货品创建请求序列号，用于问题排查  
error_code| String| 错误编码  
error_msg| String| 错误描述  
  
## **AE货品详情查询**

### **路径**

序号  
| API名称  
| path  
| url  
| 改动点  
  
---|---|---|---|---  
1| **货品详情**|  aliexpress.ascp.item.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET)| 货品详情新增信息透出，包括货品属性、标签、生命周期 相关信息。获取方法与具体字段见接口契约。  
  
### **入参**

字段| 参数类型| 必须| 中文描述  
---|---|---|---  
param0| Object| 是| demo  
channel_seller_id| Number| 是| 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id  
channel| String| 是| 渠道（可以在这个API中查询：global.seller.relation.query）  
sc_item_id| Number| 是| 货品id  
include_sc_item_lifecycle| Boolean| 否| 是否查询货品生命周期信息，本次新增  
include_sc_item_tag| Boolean| 否| 是否查询货品标签信息，本次新增  
  
### **出参**

字段| 参数类型| 中文描述  
---|---|---  
err_code| String| 错误码  
success| Boolean| 是否成功  
err_message| String| 错误信息  
data|   
|   
  
  
| logistics_attributes| String| {"0":"普货","1":"带电带磁","2":"纯电","3":"特货"}  
  
| whc_bar_code| String| 货品条码  
  
| color| String| 颜色  
  
| t_weight| String| 1  
  
| item_code| String| 货品编码erp系统的货品id  
  
| logistics_package_pic| String| 物流包裹图片  
  
| title| String| 标题  
  
| category_name| String| 类目名  
  
| sales_package_pic| String| 货品销售包装图片  
  
| extend_fields| Object| 扩展字段  
  
|   
| blength| String|   
  
  
|   
| carton_width| String|   
  
  
|   
| carton_weight| String|   
  
  
|   
| bweight| String|   
  
  
|   
| bheight| String|   
  
  
|   
| bwidth| String|   
  
  
|   
| carton_length| String|   
  
  
|   
| carton_height| String|   
  
  
| package_material| String| 包装材料  
  
| height| String| 高  
  
| brand_name| String| 品牌名  
  
| n_weight| String| 1  
  
| g_weight| String| 1  
  
| length| String| 长  
  
| specification| String| 规格  
  
| weight| Number| 重量  
  
| sc_item_id| Number| 货品id  
  
| is_hygroscopic| String| 是否易碎  
  
| customs_unit_price| String| 1  
  
| brand_id| String| 品牌id  
  
| width| String| 宽  
  
| inner_goods_pic| String| 1  
  
| category_id| Number| 类目id  
  
| is_origin| String| 是否原箱  
  
| is_jit_ware_forbid| Boolean| 是否 JIT禁禁售  
  
| is_not_salable| Boolean| 是否 SKU不可售  
  
| is_not_bind_goods| Boolean| 是否 商货未绑定  
  
| is_country_willing| Boolean| 是否选择国家仓意愿  
  
| country_willing_list| List<String>| 愿意送的国家仓"EU":欧洲、"JK":日韩、"NA":北美、"ME":中东、"SA":南美  
  
| is_standard_pcs_mgt| Boolean| 是否维护标准箱规  
  
| pcs| Long| 标准箱规数量，当维护标准箱规时存在有效。  
  
| is_star_link_activity| Boolean| 是否竞价货品  
  
| sc_item_lifecycle_info| Object| 货品生命周期信息  
  
|   
| state_code| String| 生命周期状态，值对应描述："0":无需备货、"10":可供、"20":"停供"、"30":"淘汰"、"40":"归档"  
  
| sc_item_tag_info| Object|   
  
  
|   
| inv_efficiency_tag_list| List<String>| 库存效率标签，值对应描述："isHighTurnover":低效品、"lowEffective_prom":高周转、"lowEffective_exit": 低效品-退仓  
  
|   
| is_cf_new_item_to_ib| Boolean| 是否待入库仓发新品  
  
|   
| is_top_goods| Boolean| 是否爆品  
  
|   
| season_tag_list| List<String>| 季节标签，值对应描述："Spring":春季、"Autumn":秋季、"Summer":夏季、"Winter":冬季、"Carnival":狂欢节、"SpringFestival":春节、"Christmas":圣诞节、"Easter":复活节、"Eid":开斋节、"Halloween":万圣节、"NewYear":新年元旦  
  
## **AE仓发备货单-分页查询货品**

注意：CPFR合作商家建议接单量可能为空

### **路径**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
3| AE仓发备货单-分页查询货品| aliexpress.ascp.po.erp.pageQueryItem| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.erp.pageQueryItem&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.erp.pageQueryItem&methodType=GET/POST)| 全量货品明细维度新增如下信息： 1\. 品、品仓群维度7/14/30历史销量数据 2\. 是否CPFR商家针对CPFR商家，货品明细维度新增如下信息 3\. 是否开放销量预测 4\. 建议接单量  
  
### **入参**

无变化

名称| 类型| 是否必须| 描述  
---|---|---|---  
channel_user_id| Number| 否| 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id  
merchant_code| String| 是| 经营组织 {全托管:AECHOICE}  
page_index| Number| 否| 当前页，默认1。  
page_size| Number| 否| 分页大小，最大200个，默认20。  
purchase_order_no| String| 是| 备货单号  
  
### **出参**

API参数名称| 参数类型| 描述  
---|---|---  
result| Object| demo  
data| Object[]| demo  
po_line_id| Number| 扩展使用（当业务支持一个PO单多个相同sc_item_id场景使用)  
sc_item_id| Number| 货品ID  
sc_item_code| String| 货品编码  
title| String| 货品名称  
quantity| Number| 备货数量  
confirm_qty| Number| 确认数量  
sent_qty| Number| 已创建发货单数  
received_normal_qty| Number| 收货正品数量。  
ext_fields| String| 扩展使用kv。{productIdList:商品id列表(逗号分隔,可能为空表示不存在)，pictureUrl:商品图片(可能为空表示不存在)，scItemSales7 : 品维度近7天历史销量，scItemSales14: 品维度近14天历史销量，scItemSales30: 品维度近30天历史销量，scItemStoreGroupSales7: 品仓群近7天历史销量，scItemStoreGroupSales14: 品仓群近14天历史销量，scItemStoreGroupSales30: 品仓群近30天历史销量,scItemFcst7 : 品维度7天预测销量，scItemFcst14: 品维度14天预测销量，scItemFcst30: 品维度30天预测销量，scItemStoreGroupFcst7: 品仓群近7天预测销量，scItemStoreGroupFcst14: 品仓群近14天预测销量，scItemStoreGroupFcst30: 品仓群近30天预测销量说明：销量数据精度：支持2位小数，历史销量可见性：全量开放透出，预测销量仅CPFR商家开启后可见  
barcode| String| barcode  
received_defective_qty| Number| 收货瑕疵品数量  
can_consign_qty| Number| 剩余可发货数量。(等于0时，表示不能继续发货， 其他部分发货场景会自动计算， 默认等于供应商确认数量)  
min_confirm_qty| Number| 最小确认数量  
length| Number| 长度（mm）  
width| Number| 宽度（mm）  
height| Number| 高度（mm）  
weight| Number| 重量（g）  
productPcs| Number| 箱规  
isStandardPcsMgt| Boolean| 是否箱规管理  
cpfr_supplier| Boolean| 是否CPFR商家, true-是，false-否，为建单时刻快照信息  
cpfr_open_sales_fcst| Boolean| 是否开放销量预测，仅CFPR商家开放  
sug_confirm_qty| Number| 建议接单数量，仅CFPR商家且绑定SKU编码的会返回，当平台无法给出建议量时，可能为空  
page_size| Number| 分页大小  
current_page| Number| 分页页码  
total_count| Number| 明细总数  
success| Boolean| 是否成功  
error_code| String| 错误码  
error_msg| String| 描述  
  
实例：暂无，待补充

## **写入商家库存数据**

### **路径**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
4| 写入商家库存数据| aliexpress.ascp.cfpr.createSkuCodeInv| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=21022&path=aliexpress.ascp.cpfr.createSkuCodeInv&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=21022&path=aliexpress.ascp.cpfr.createSkuCodeInv&methodType=POST)| 本次新增，实时同步商家SKU编码维度的AE独享在仓可用库存/AE独享在途可用库存件数给平台用于备货协同，覆盖式更新  
  
### **入参**

API参数名称| 参数类型| 必须| 中文描述  
---|---|---|---  
param0| Object| true|   
  
merchant_code| String| true| 全托管请填写AECHOICE，半托管请填写AEFF  
channel_user_id| Number| true| 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id  
sku_code_list| Object[]| true| 商家SKU编码列表，上限20个  
sku_code| String| true| 商家SKU编码，长度限制要求不超过64个字符，不支持特殊字符集或中文  
inventory_type| Number| true| 商家库存类型：1-AE独享在仓可用库存；302-AE独享在途可用库存  
quantity| Number| true| 商家库存数量，要求整数，取值范围[0-999999]  
  
### **出参**

API参数名称|   
| 参数类型| 中文描述  
---|---|---|---  
result|   
| Object| demo  
data|   
| List| SKU编码维度的结果返回  
success| success| Boolean| SKU编码维度是否成功  
sku_code| sku_code| String| SKU编码  
error_code| error_code| String| SKU编码维度错误码  
error_msg| error_msg| String| SKU编码维度错误信息  
success|   
| Boolean| 是否成功，入参校验失败、商家身份、非CFPR校验等拦截返回  
error_code|   
| String| 错误码  
error_msg|   
| String| 错误信息  
  
### **错误码**

**错误码**| **错误信息**| **解决方案**  
---|---|---  
ILLEGAL_ARGUMENT| illegal argument| 请检查入参  
SUPPLIER_EMPTY| supplier is empty| 请检查传入商家  
NO_CFPR_SUPPLIER| supplier is not support cfpr| 请检查当前店铺是否已加入CFPR  
NO_CFPR_BINDING_SKU_CODE| sku code is not binding sc item id| 请先将SKU编码绑定平台货品  
  
## **退仓单查询API**

### **路径**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
5| 退仓单查询| aliexpress.ascp.ro.erp.pageQuery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.ro.erp.pageQuery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.ro.erp.pageQuery&methodType=GET/POST)| 寄付单据新增快递公司名称和快递单号列表  
  
### **入参**

无变化

### **出参**

API参数名称  
| 参数类型  
| 示例值  
| 中文描述  
| 备注  
---|---|---|---|---  
total_page  
| String  
| 11  
| 总页数  
|   
  
success  
| Boolean  
| true  
| 是否成功  
|   
  
page_size  
| Number  
| 101  
| 分页大小  
|   
  
total_count  
| Number  
| 100  
| 总条数  
|   
  
current_page  
| Number  
| 1  
| 当前页  
|   
  
error_code  
| String  
| ERROR_CODE  
| 错误码  
|   
  
message  
| String  
| 查询参数错误  
| 错误信息  
|   
  
data  
| Object[]  
| []  
| 查询返回的结果数组  
|   
  
return_order_no  
| Number  
| 1  
| 退供单号  
|   
  
supplier_id  
| Number  
| 1  
| 供应商ID|   
  
supplier_name| Number  
| 1  
| 供应商名称  
|   
  
store_code| String  
| 1  
| 仓编码  
|   
  
biz_status| Number  
| 1  
| 业务状态|   
  
return_type| Number  
| 1  
| 退供单类型  
|   
  
inventory_type| Number  
| 21  
| 库存类型|   
  
source_channel| Number  
| 1  
| 建单来源|   
  
return_reason| Number  
| 1  
| 退仓原因|   
  
sku_count| Number  
| 1  
| sku数量  
|   
  
total_qty_dec| Number  
| 10  
| 下单总数量  
|   
  
total_return_qty_dec| Number  
| 1  
| 实际出库总数量|   
  
logistics_no| Number  
| 1  
| 物流单号  
|   
  
gmt_outbound| Number  
| 1  
| 出库时间|   
  
gmt_create| Number  
| 1  
| 创建时间|   
  
tenant_id| Number  
| 1  
| 租户编码|   
  
delivery_type| Number| 1| 退仓方式|   
  
carriers_name| String| AE-菜鸟-跨越退供业务| 快递公司名称（本次新增）| 仅寄付单据有值  
tms_order_list| String| KY400089794123123,KY400089794456456| 快递单号列表（本次新增）| 仅寄付单据且部分出库之后状态的单据有值  
  
  


## **销量计划指标查询API**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
6| 销量计划指标查询| aliexpress.ascp.salesplan.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.salesplan.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.salesplan.get&methodType=GET/POST)| 本次为新增，支持货品查询未来7/14/30天销量预测数据  
  
### **入参**

API参数名称| 参数类型| 必须| 中文描述  
---|---|---|---  
param0| Object| true|   
  
merchantCode| String| true| 全托管请填写AECHOICE，半托管请填写AEFF  
channelSellerId| Number| true| 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id  
scItemId| String| true| 货品ID  
  
### **出参**

API参数名称| 参数类型| 中文描述  
---|---|---  
success  
| Boolean  
| 是否成功  
  
errorCode  
| String  
| 错误码  
errorMessage| String| 错误信息  
data| String| 指标数据对象  
salesPlanBy7d| Number| 7天销量预测汇总  
salesPlanBy14d| Number| 14天销量预测汇总  
salesPlanBy30d| Number| 30天销量预测汇总  
  
  


## 分页查询商家仓缺货预警SKU信息**API**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
7| 分页查询缺货单据| aliexpress.ascp.stock.plan.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.stock.plan.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.stock.plan.query&methodType=GET)| 本次为新增，支持使用商家仓SKU编码查询商家仓库存缺口  
  
### **入参**

**API参数名称**| **参数类型**| **是否必填**| **示例值**| **中文描述**  
---|---|---|---|---  
order_codes| String[]| false| ["RP20261161052481614066262"]| 单据号列表，非必填  
merchant_code| String| true| CSAECHOICE| 账套，必填  
channel_seller_id| String| false| 2671514005| 渠道selllerId，全托必填  
sellerId| String| true| 200042360| 商家id  
page_index| String| false| 1| 页码  
pageSize| String| false| 20| 条数， 20， 50， 100，最大100  
sku_code_list| String[]| false| ["WJZE1U98-2"]| sku编码列表  
  
#### **入参示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

["RP20261161052481614066262"], -- 单据

"CSAECHOICE", -- 账套

"2671514005", -- 渠道id

"200042360", -- sellerid

1, -- 页码

20, -- 条数

["WJZE1U98"] -- sku编码

### **出参**

API参数名称| 参数类型| 示例值| 中文描述  
---|---|---|---  
result >| Object| {}| 结果对象  
success|  boolean| true| 是否成功  
error_code|  string| "SCM_SUCCESS"| 错误码  
error_message|  string| ""| 错误信息  
model|  Object|  [ { "merchantCode": "CSAECHOICE", "bizStatusDesc": "执行中", "riskInventoryLevelDesc": "仓发缺货预警", "gapInv": "41.05", "groupId": 1060121, "orderCode": "RP20261161052481614066262", "id": 1833502, "bizStatus": "EXECUTING", "riskInventoryLevel": 40, "skuCode": "WJZE1U98-2", "goodsIdList": "1012511834249,1008057999463,994697982274" } ]| 数据结果集，jsonObject，透出字段可配置  
  
  


#### **model参数详情**

**参数名称**| **参数类型**| **中文描述**  
---|---|---  
merchantCode| string| 账套编码  
gmtModified| long| 单据更新时间（时间戳）  
bizStatusDesc| string| 单据状态描述  
riskInventoryLevelDesc| string| 缺货风险描述  
groupId| long| cpfr组织id  
riskInventoryLevel| int| 缺货风险等级（40 =>缺货预警）  
goodsIdList| string| 货品id列表  
onWayQty| string| 平台仓在途库存（源类型int）  
supplierWarehouseQty| string| 商家仓在仓库存（源类型double）  
totalDemand| string| 目标备货天数需求总量（源类型double）  
targetStockDays| int| 目标备货天数  
gapInv| string| 库存缺口（源类型double）  
orderCode| string| 单据编码  
id| long| 单据id  
warehouseQty| string| 平台仓在仓库存（源类型int）  
skuDos| string| sku可售天数（源类型int）  
bizStatus| string| 单据状态（暂时只有EXECUTING）  
skuCode| string| sku编码  
  
#### **出参示例：**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"success": true,

"error_code": "SCM_SUCCESS",

"model": [

{

"merchantCode": "CSAEFF",

"gmtModified": 1769069429000,

"bizStatusDesc": "执行中",

"riskInventoryLevelDesc": "仓发缺货预警",

"groupId": 1060121,

"riskInventoryLevel": 40,

"goodsIdList": "818266850491,826670339383,822409995003,818450453516,822564334843,822409783444,824332942988,824526621283,824333338362,824661520373,824661000378,822377807900,824650824730,824663480284,818263254172",

"onWayQty": "0",

"supplierWarehouseQty": "0.0",

"totalDemand": "7.04",

"targetStockDays": 31,

"gapInv": "7.04",

"orderCode": "RP20261142047281607450399",

"id": 597597,

"warehouseQty": "0",

"skuDos": "0",

"bizStatus": "EXECUTING",

"skuCode": "467797|1|1"

}

]

},

"request_id": "21012d8417689793987851357",

"_trace_id_": "0b84582d17689793985725720e1573"

}

## 分页查询商家仓缺货预警SKU信息**API**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
8| 查询CPFR商家信息| com.aidc.supplier.facade.isv.cpfr.queryGroupMember| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=com.aidc.supplier.facade.isv.cpfr.queryGroupMember&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=com.aidc.supplier.facade.isv.cpfr.queryGroupMember&methodType=GET)| 0226新增，用以提供查询CPFR商家  
  
### 入参

API参数名称| 参数类型| 是否必须| 中文描述  
---|---|---|---  
request| Object| true|   
  
channel_user_id| Number| true| 渠道seller id（可以在这个API中查询：global.seller.relation.query），全托管此字段必填，请使用business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id, 当bizType=288000，即为半托管时，该字段选填  
merchant_code| String| true| 店铺的模式正式全托管: AECHOICE正式半托管: AEFF  
  
### 出参

API参数| 参数类型| 实例值| 中文描述  
---|---|---|---  
result| Object|   
|   
  
data| Object|   
|   
  
merchant_code| String| AECHOICE/AEFF| 店铺的业务模式(AE的租户)  
member_status| Number| 2 - 正式成员| CPFR-成员状态  
group_type| Number| 3 - CPFR群| 群类型  
group_permissions| String[]| 见中文描述| 群组织权限 - (当前支持)"openSalesForecastSnapshot": "开放销量预测快照""enableStockoutWarning": "开启缺货预警""autoOrderAcceptance": "自动接单"  
error_code| String|   
| 错误码  
error_msg| String|   
| 错误文案  
success| Boolean|   
|   
  
  
###
