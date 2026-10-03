# JIT定仓逻辑迭代-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2028
- **Section**: All Announcements
- **docId**: 2028
- **Author**: WB01077531
- **Last modified**: 2026-05-08 11:54:20
- **Views**: 7071

---

JIT定仓逻辑迭代-ISV技术手册

---

## 中文原文

# **业务背景和价值**

随着合网推进，在合网三期推进过程中，商家频繁反馈JIT有多个城市发货上门揽需求无法满足，同时行业同学也反馈因JIT无法满足同一个店铺商家多地发货，影响行业头部商家开发，核心原因为JIT基于仓群+默认地址定就近分拨仓，每个店铺只有1个默认地址，无法满足商家需要定多个城市仓上门揽的需求，本次项目核心建立JIT商家一商发多仓的能力；

# **时间节奏**

2.1、项目范围：跨境全托JIT+半托JIT业务

1、采购单首次定仓为以下仓库的不支持换仓：DGU011，DGU033，TONGYOU001，YIDAI001，TRAN_STORE_A8800290001。

2、其余仓code且采购单状态为：待组包发货 支持换仓

3、特殊说明：一个PO单最多支持换仓20次，若超出次数，则不支持再次换仓。

2.2、AE卖家工作台上线时间：1月27号开始进行发布和商家灰度。

  1. 灰测时，会by商群进行逐步放量测试。卖家工作台灰度期间允许灰测的商家在组包发货时更新定仓信息。



2.3、ISV灰测逻辑：允许ISV自由测试

2.4、API上线时间（ISV可以正式调用的时间）：**2026年1月27日 ISV开发完成时间（业务期望时间）：3月5号**

2.5、ISV不改造对商家的具体影响：平台支持商家在平台定仓基础上做改仓，从而满足商家使用揽收服务送最近仓。①商家做一商发多仓能力不支持。②商家就近发货地址无货，只能自寄到规定仓，成本更高且容易命中处罚。

# **API及改动点**

## **业务流程图/卖家工作台DEMO**

## **商家操作流程**

### **卖家工作台demo**

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1769760565818-6a746ced-bf26-4bcf-b047-420cdf34ac9a.png)

## **API介绍**

**注意：ISV调用顺序：****先根据发货地址查仓的能力判断是否可以定新仓，再调用JIT采购单批量改仓接口，最后再调用组包发货的接口，一定不要并行请求，按顺序请求，否则可能出现乱序问题**

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| 根据发货地址查询新仓| aliexpress.ascp.pickup.queryFulfillWarehouse| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.pickup.queryFulfillWarehouse&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.pickup.queryFulfillWarehouse&methodType=GET/POST)| 新增API，支持isv商家根据地址查询可定的仓信息，商家可基于查询出的发货地址可定的仓，判断是否需要更新仓入参： 发货地址出参： 仓code 仓名称 仓地址信息（JIT联系人信息）  
2| AliExpressJIT入库单改仓API| aliexpress.ascp.po.change.warehouse| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.change.warehouse&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.change.warehouse&methodType=GET/POST)| 新增API，支持isv商家批量修改采购单的仓，再根据修改后的仓进行发货（上门揽/自寄）接口限制条件：1、采购单定仓为：DGU011,DGU033,TONGYOU001，YIDAI001，不支持换仓2、状态为：待组包发货的订单才支持换仓3、同批次只允许相同地址换相同的仓4、批量支持10个入参发货地址JIT入库单上的仓编码根据发货地址查询新目的仓JIT发货单明细业务编码JIT入库单号出参：成功/失败失败原因JIT发货单改仓结果明细业务编码JIT入库单号是否改仓成功改仓失败原因  
3| 创建揽收单| aliexpress.ascp.po.createPickupOrder| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupOrder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupOrder&methodType=GET/POST)| JIT创建揽收单去除预告重量（estimated_weight），预估体积（estimated_volume）必填校验，卖家工作台灰度全量后发布  
  
### **提供根据发货地址查仓的能力**

接口路径：aliexpress.ascp.pickup.queryFulfillWarehouse

⚠️特别注意：若发货地址无市、区或者街道（如东莞无区地址），对应字段可不填，系统优先取最细粒度地址查询，需注意：市、区、街道至少得传递一个

入参：

名称|   
| 类型| 是否必须| 描述  
---|---|---|---|---  
biz_type|   
| Number| true| 业务租户Id，全托管：5110000，半托管：7668000  
address_dto|   
| Object| true| 发货地址  
  
| address| String| true| 详细地址（不拼接省市区街道）  
  
| province| String| true| 省名称  
  
| city| String| false| 市名称  
  
| county| String| false| 区名称  
  
| street| String| false| 街道名称  
  
| province_id| String| true| 省ID  
  
| city_id| String| false| 市ID  
  
| county_id| String| false| 区ID  
  
| street_id| String| false| 街道ID  
scene_code|   
| String| true| 场景码，固定值：JIT  
channel_user_id|   
| Number| true| 渠道seller id（可以在这个API中查询：global.seller.relation.query），全托管此字段必填，请使用business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id, 当bizType=288000，即为半托管时，该字段选填  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"biz_type": 5110000,

"address_dto": {

"address": "测试地址",

"province": "浙江省",

"city": "金华市",

"county": "义乌市",

"street": "稠江街道",

"province_id": "330000",

"city_id": "330700",

"county_id": "330782",

"street_id": "330000"

},

"channel_user_id": 1234,

"scene_code": "JIT"

}

出参：

名称|   
|   
| 类型| 描述  
---|---|---|---|---  
data|   
|   
| Object| 仓信息  
  
| warehouse_code|   
| String| 仓库编码  
  
| warehouse_name|   
| String| 仓库名称  
  
| address_dto|   
| Object| 仓库地址  
  
|   
| country| String| 国家  
  
|   
| province| String| 省  
  
|   
| city| String| 市  
  
|   
| county| String| 区  
  
|   
| street| String| 街道  
  
|   
| address| String| 详细地址  
  
|   
| zipCode| String| 邮编  
success|   
|   
| Boolean| 接口调用是否成功  
error_code|   
|   
| String| 错误编码  
error_msg|   
|   
| String| 错误描述  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ascp_pickup_queryFulfillWarehouse_response": {

"result": {

"data": {

"warehouse_name": "TEST",

"warehouse_code": "测试仓",

"address_dto": {

"country": "中国",

"address": "测试地址",

"province": "浙江省",

"city": "杭州市",

"county": "萧山区",

"street": "靖江街道"

}

},

"success": true

}

}

}

### **JIT采购单批量改仓接口**

  1. 范围：AE全半托JIT采购单
  2. 接口：aliexpress.ascp.po.change.warehouse
  3. 限制：最大支持跨店铺10单



入参：

名称|   
| 类型| 是否必填| 描述  
---|---|---|---|---  
biz_type|   
| Number| true| 业务租户Id，全托管：5110000，半托管：7668000  
channel_user_id|   
| Number| true| 渠道seller id（可以在这个API中查询：global.seller.relation.query），全托管此字段必填，请使用business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id, 当bizType=288000，即为半托管时，该字段选填  
source_warehouse_code|   
| String| 是| JIT入库单上的仓编码  
target_warehouse_code|   
| String| 是| JIT入库单上需要新定的仓编码  
addressRequest|   
|   
| 是| 发货地址  
  
| province_id| String| 是| 省份ID   
  
| province| String| 是| 省份名称  
  
| city_id| String| 市、区、县不能同时为空| 城市ID  
  
| city| String| 市、区、街道不能同时为空| 城市名称  
  
| county_id| String|   
| 区ID  
  
| county| String|   
| 区名称  
  
| street_id| String|   
| 街道ID  
  
| street| String|   
| 街道名称  
  
| address| String| 是| 地址  
detail_request_list|   
| List| 是| JIT采购单号列表（支持跨店铺最大10单）  
  
| merchant_code| String| 是| 业务租户编码，全托管：AECHOICE；半托管：AEFF；  
  
| purchase_order_no| String| 是| JIT采购入库单  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"address_request": {

"address": "XXX",

"city": "温州市",

"city_id": "330300",

"county": "中国",

"county_id": "330383",

"province": "浙江省",

"province_id": "330000",

"street": "仓前街道"

},

"detail_request_list": [

{

"purchase_order_no": "PONYXXXX",

"merchant_code": "AECHOICE"

}

],

"source_warehouse_code": "TRAN_STORE_1",

"target_warehouse_code": "TRAN_STORE_2"

}

]

出参：

名称|   
|   
| 类型| 描述  
---|---|---|---|---  
data|   
|   
| Object| 仓信息  
  
| source_warehouse_code|   
| String| JIT入库单上的仓编码  
  
| target_warehouse_code|   
| String| JIT入库单上需要新定的仓编码  
  
| detail_result_list|   
| List| JIT入库单结果明细  
  
|   
| merchant_code| String| 业务租户编码，全托管：AECHOICE；半托管：AEFF；  
  
|   
| purchase_order_no| String| JIT采购入库单  
  
|   
| success| String| 改仓是否成功  
  
|   
| message| String| 改仓失败原因  
success|   
|   
| Boolean| 接口调用是否成功  
error_code|   
|   
| String| 错误编码  
error_msg|   
|   
| String| 错误描述  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

"detail_result_list": [

{

"purchase_order_no": "PONYXXXX",

"success": true,

"merchant_code": "AECHOICE"

}

],

"source_warehouse_code": "TRAN_STORE_1",

"target_warehouse_code": "TRAN_STORE_2"

},

"success": true

}

### **JIT采购单批量改仓消息发送**

  1. 当JIT采购入库单改仓成功后，会发送消息
  2. 消息名称：AE-JIT采购单状态变动消息
  3. 消息内容
  4. targetWarehouseCode:改仓成功后的JIT入库单上的仓编码
  5. sourceWarehouseCode:改仓成功后的来源仓编码
  6. changeWarehouseTime:改仓时间戳
  7. changeWarehouseCount：改仓次数，最大不超过20次



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"order_status": "REFUND_SUCCESS",

"login_id": "12345",

"out_id": "123456789",

"order_id": "987654321",

"status_update_time": "1681216931000",

"extraParams": {

"targetWarehouseCode": "store2",

"sourceWarehouseCode": "store1",

"changeWarehouseTime": "1769400851000",

"changeWarehouseCount": "5"

}

}

### **JIT创建揽收单接口**

  1. 改造点：JIT创建揽收单入参去除预告重量（estimated_weight）、预估体积（estimated_volume）必填校验，其他字段保持不变，卖家工作台灰度全量后发布，若不再填写预告重量、预估体积无需再调用查询揽收单预估费用（aliexpress.aidc.pickup.costEstimate）



入参：

名称|   
| 类型| 是否必填| 描述  
---|---|---|---|---  
order_type|   
| Number| true| 单据类型 1:入库单  
estimated_pickup_date|   
| String| false| 预计揽收时间 yyyy-MM-dd  
car_type|   
| Number| false| 车型 2: 额定载重2T，核载体积15方，长宽高4.2*1.9*1.9 3: 额定载重12T，核载体积45方，长宽高7.6*2.4*2.7 4: 额定载重15T，核载体积55方，长宽高9.6*2.4*2.7 7: 其它  
biz_type|   
| Number| true| 业务租户Id，全托管 场景请填写 5110000, choice2.0(AEG)场景填: 288000  
estimated_weight|   
| String| false| 预估重量 kg，JIT非必填，仓发必填  
shipping_method|   
| Number| false| 物流方式 1:零担 2:整车 3:其它  
estimated_box_number|   
| Number| true| 预估箱数  
contact_info_dto|   
| Object| true| 联系人  
  
| area| String| true| 区域  
  
| address| String| true| 地址  
  
| area_id| Number| true| 区域Id  
  
| phone| String| true| 电话  
  
| name| String| true| 姓名  
  
| address_context| String| true| 详细地址 {"provCode":"110000","areaCode":"110102","cityCode":"110100","streetCode": "110102012"，"prov":"北京","city":"北京市","area":"西城区","street":"什刹海街道","addressDetail":"详细的地址"}  
  
| street_id| String| false| 街道地址id  
estimated_volume|   
| String| false| 预估体积 m³，JIT非必填，仓发必填  
order_no_list|   
| String[]| true| 采购单号,上限200  
channel_user_id|   
| Number| true| 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id  
return_type|   
| Number| false| 异常处理方式, 0代表退回  
return_contact_info_dto|   
| Object| false| 异常退货联系人  
  
| area| String| false| 区域  
  
| address| String| false| 地址  
  
| area_id| String| false| 区域Id  
  
| phone| String| false| 电话  
  
| name| String| false| 姓名  
  
| address_context| String| false| 详细地址 {"provCode":"110000","areaCode":"110102","cityCode":"110100","prov":"北京","city":"北京市","area":"西城区","addressDetail":"详细的地址"}  
estimated_fee|   
| String| false| 预估揽收费用  
expected_pick_time_start|   
| String| false| 预计揽收时间窗口-开始（yyyy-MM-dd HH:mm:ss），若商家填写需校验约揽时间切片有效性，即校验BY时间切片可用窗口期填写，平台会提供揽收可约时间日历查询接口，若查询异常情况或者无时间切片返回时，ISV不传值即可  
expected_pick_time_end|   
| String| false| 预计揽收时间窗口-结束（yyyy-MM-dd HH:mm:ss），若商家填写需校验约揽时间切片有效性，即校验BY时间切片可用窗口期填写，平台会提供揽收可约时间日历查询接口，若查询异常情况或者无时间切片返回时，ISV不传值即可  
version|   
| Number| false| ISV接口版本 02 标识升级至jit批次揽，在全量升级前，该字段标记调用方是否主动升级到批次揽流程中。 ⚠️即使商家实组只有一个大包场景，也需传该值，平台内部识别该字段标记调用方是否主动升级到批次揽流程中，在平台要求的全量切换时间点后不再消费该字段，会自动默认走批次揽新流程  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"biz_type": 5110000,

"channel_user_id": 1234,

"estimated_pickup_date": "2026-01-27",

"contact_info_dto": {

"address": "浙江省温州市乐清市仙溪镇温州地址",

"address_context": "{\"area\":\"乐清市\",\"areaCode\":\"330382\",\"addressDetail\":\"温州地址测试\",\"provCode\":\"330000\",\"city\":\"温州市\",\"cityCode\":\"330300\",\"prov\":\"浙江省\"}",

"area": "乐清市",

"area_id": 330382,

"name": "温州地址",

"phone": "1234"

},

"estimated_box_number": 2,

"order_no_list": [

"PONY1234"

],

"order_type": 1,

"version": 2,

"expected_pick_time_start": "2026-01-27 12:00:00",

"expected_pick_time_end": "2026-01-27 16:00:00"

}

出参：

名称|   
| 类型| 描述  
---|---|---|---  
data|   
| Object| 接口调用成功时返回揽货单号，失败是为空  
attach|   
| Object| 附加参数  
  
| pickup_order_package_codes| String[]| 大包号  
  
| use_std_package_protocal| String| 是否批次约揽  
success|   
| Boolean| 接口调用是否成功  
error_code|   
| String| 错误编码  
error_msg|   
| String| 错误描述  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_ascp_po_createPickupOrder_response": {

"result": {

"data": "PUO********",

"success": true,

"attach": {

"pickup_order_package_codes": {

"string": [

"PUO********002",

"PUO********001"

]

},

"use_std_package_protocal": "true"

}

}

}

}

### **ISV的商家发货流程SOP：**

原定仓：

A地址--A仓

改仓：

B地址--B仓

创建揽收单：

A地址---采购单上地址B仓

若A地址B仓有揽收线路--则创单成功，发货地是A地址

若A地址B仓无揽收线路--则创单失败。提示：
