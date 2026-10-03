# POP&半托管-收支记录&结算概览&订单明细查询-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1789
- **Section**: All Announcements
- **docId**: 1789
- **Author**: WB855413
- **Last modified**: 2025-02-21 11:56:08
- **Views**: 6031

---

POP&半托管-收支记录&结算概览&订单明细查询-ISV对接手册

---

## 中文原文

# 一、业务背景和价值

  


随着半托管订单体量爆发式的增长，商家在半托管对账方面的诉求日渐强烈，众多商家通过多种渠道反馈，希望平台能够将对账相关的字段开放给到ERP服务商，方便商家多店铺数据闭环在ERP系统里面进行更多智能化处理，提升对账的准确性和效率，此部分API需求可以极大鼓舞商家将半托管业务做大做强。

鉴于资金相关API开放会在一定程度上影响平台回款和资金活动报名，所以在API开放的同时也要兼顾平台意志的落地，需要ISV配合平台加强对商家关于回款/公告等重要信息的透传。

#   


  


# 二、对接要求

##   


## 1、背景

为了保障平台回款及资金活动报名不受影响，本次API开放的前提是需要ISV伙伴将卖家工作台现有资金相关功能嵌入ERP后台，以保障商家可以及时查看资金及相关活动情况，及时还款。

##   


## 2、API调用的具体要求

  


**以下仅对商用ISV伙伴生效，自研商家不受以下约束**

  


**2.1 ERP侧配合在商家群宣发资金相关活动**

配置资金活动跳转，由于资金活动不定期更换，后续会涉及替换跳转链接

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1740109682785__8iCY.png)

  


**2.2、透出****欠款金额****并给出“****去还款****”按钮，****商家可通过ERP后台跳转至卖家工作台进行还款**

欠款显示金额，去还款为跳转链接，整体页面可以参考卖家工作台

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1740109740109__hn7F.png)

##   


## 3、违规及处罚

关于以上“API调用的具体要求”的内容，如果ISV伙伴不能全部满足则平台可以在未经告知的情况下暂停API调用，因此所产生的一切风险、责任和费用均由ISV伙伴承担，感谢您的理解和配合。

#   


  


# 三、API权限组等

  


本期开放**POP及半托管订单，收支记录相关字段，** 其他对账相关API逐步迭代开放。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1740109771297__5wVX.png)

##   


## I.收支费用项查询接口

###   


### 1、Open API

路径:aliexpress.fund.merchant.recipet.config.query

**API权限组:全球速卖通-结算信息查询**

**API类目:AE-结算**

###   


###  2、Open API文档

[https://open.aliexpress.com/doc/api.htm#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21451&path=aliexpress.fund.merchant.recipet.config.query&methodType=GET/POST)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1740109804573__x8rl.png)

###   


### 3、调用方式

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

IopClient client = new IopClient(url, appkey, appSecret);

IopRequest request = new IopRequest();

request.setApiName("aliexpress.fund.merchant.recipet.config.query");

IopResponse response = client.execute(request, accessToken, Protocol.TOP);

System.out.println(response.getBody());

Thread.sleep(10);

###   


### 4、入参

不需要传值

###   


### 5、出参

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1740109915820__zWeQ.png)

  


PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"data": [

{

"code" = 收支流水类型 示例："AE_EU_ENVIRONMENT_DEDUCT@AE_EU_ENVIRONMENT_FEE_ITEM@BATCH_DEDUCT",

"name" = 收支流水类型中文 示例："环保费(EPR)代缴"

}

],

"success": "true"

},

"code": "0",

"request_id": "0ba2887315178178017221014"

}

##   


## II.收支记录开放接口

###   


### 1、Open API

路径:aliexpress.fund.merchant.recipet.flowdetail.query

**API权限组:全球速卖通-结算信息查询**

**API类目:AE-结算**

###   


###  2、Open API文档

[https://open.aliexpress.com/doc/api.htm#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21451&path=aliexpress.fund.merchant.recipet.flowdetail.query&methodType=GET/POST)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1740109949812__j3VL.png)

###   


### 3、调用方式

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

IopClient client = new IopClient(url, appkey, appSecret);

IopRequest request = new IopRequest();

request.setApiName("aliexpress.fund.merchant.recipet.flowdetail.query");

request.addApiParameter("orderId", "123");

request.addApiParameter("pageSize", "20");

request.addApiParameter("receiptFlowTypes", "[]");从aliexpress.fund.merchant.recipet.config.query接口获取

request.addApiParameter("pageNo", "1");

request.addApiParameter("currency", "USD");

request.addApiParameter("endTimestamp", "1685862820059");

request.addApiParameter("startTimestamp", "1680862820049");

IopResponse response = client.execute(request, accessToken, Protocol.TOP);

System.out.println(response.getBody());

Thread.sleep(10);

###   


### 4、入参

API参数名称| 参数类型| 描述  
---|---|---  
orderId| String| 订单ID  
pageSize| Number| page_size  
receiptFlowTypes| String[]| 费用receipt_flow_types  
pageNo| Number| page_no  
currency| String| 币种  
endTimestamp| Number| 大于2020-01-01，结束时间和开始时间相差60天内  
startTimestamp| Number| 大于2020-01-01，结束时间和开始时间相差60天内  
  
####   


#### 4.1、通过orderId查询 -> orderId is not null

约束：若orderId传值，其他字段不能传值。

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"orderId": "1105390937405193",

"pageSize": 20,

"receiptFlowTypes": [

"" 

],

"pageNo": 1,

"currency": null,

"endTimestamp": null,

"startTimestamp": null

}

]

[

{

"orderId": "1105390937405193",

"pageSize": 20,

"pageNo": 1

}

]

####   


#### 4.2、不通过orderId查询 -> orderId is null

约束：orderId 为空 or 不传

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

StartTimestamp != null, "StartTimestamp is null";

EndTimestamp != null, "EndTimestamp is null";

EndTimestamp >= '2020-01-01', "EndTimestamp must be greater than 2020-01-01";

StartTimestamp >= min_timestamp, "StartTimestamp must be greater than 2020-01-01";

EndTimestamp - StartTimestamp() <= 60天, "The difference between startTimestamp and endTimestamp must be within 60 days.";

PageNo != null, "PageNo is null";

PageNo >= 1, "PageNo must be greater than 1";

PageSize != null, "PageSize is null";

PageSize <= 20, "PageSize cannot be greater than 20";

  


"receiptFlowTypes": [

"" \--从上个接口查询

]

###   


### 5、出参

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1740110034060__Wj91.png)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"code": "0",

"data": {

"totalAmount" = 明细总条数,

"receiptFlowSums" = 对不同币种的收入&支出汇总,

"currency" = 币种,

"revenueAmountLong" = 收入金额 单位分,

"expenditureAmountLong" = 支出金额 单位分,

"receiptFlowRecords": [

{

"receiptFlowAmount" = 该笔流水金额,

"fromIdentityType" = 出资方, 示例：SELLER

"receiptFlowName" = 收支流水名称-中文, 示例：联盟佣金

"tradeOrderId" = 订单ID,

"receiptFlowRemark" = 收支流水备注, 示例：Trade Order 1234, Product 123, EPR_ECO_CONTRIBUTIONS-PKG

"receiptFlowTime" = 收支流水时间戳,

"receiptFlowType" = 收支流水类型, 示例：AE_EU_ENVIRONMENT_DEDUCT@AE_EU_ENVIRONMENT_FEE_ITEM@BATCH_DEDUCT

"receiptFlowId" = 收支流水ID,

"receiptFlowCurrency" = 收支流水币种, 示例：USD\CNY

"toIdentityType" = 入资方, 示例：PLATFORM

"revenueAndExpenditureType" = 收支or支出 示例：EXPENDITURE\\\REVENUE

}

],

"success": "success"

},

"request_id": "0ba2887315178178017221014"

}

##   


## III.欠款查询

###   


### 1、Open API

路径:aliexpress.fund.merchant.recipet.debt.query

**API权限组:全球速卖通-结算信息查询**

**API类目:AE-结算**

###   


###  2、Open API文档

同上-收支费用项查询接口

###   


### 3、调用方式

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

IopClient client = new IopClient(url, appkey, appSecret);

IopRequest request = new IopRequest();

request.setApiName("aliexpress.fund.merchant.recipet.debt.query");

IopResponse response = client.execute(request, accessToken, Protocol.TOP);

System.out.println(response.getBody());

Thread.sleep(10);

###   


### 4、入参

不需要（同上-收支费用项查询接口）

###   


### 5、出参

参数含义：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1740110079060__B5x0.png)

  


出参样式：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_fund_merchant_recipet_debt_query_response": {

"result": {

"data": {

"list_elements": [

{

"amountInMinorUnit": 0,

"currencyCode": "CNY"

},

{

"amountInMinorUnit": 28691,

"currencyCode": "USD"

}

]

},

"success": true

},

"request_id": "2102e76417258048446307130"

}

}

  


##   


## IV.订单明细查询

###   


### 1、功能

查询商家子单明细

###   


### 2、范围

笔笔结订单

###   


### 3、使用方式

  1. **Open API**
  2. 路径：aliexpress.fund.merchant.orderdetail
  3. API权限组：全球速卖通-结算信息查询
  4. API类目：AE-结算
  5. **入参**



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1740110116918__UfZE.png)

  


  


解释：

 _入参校验规则：_

CurrentPage 必填 PageSize() <= 50 && CurrentPage() >= 1

orderId 为空

TimeSelect() != null

StartTimestamp() >= 1577808000000L

EndTimestamp() >= 1577808000000L

EndTimestamp() -StartTimestamp()<=90天

StatType() 不为空

orderId 不为空 

TimeSelect() == null

AdditionalParameter() == null

SettleStatus() == null

  1. settleStatus
  2. 含义：结算状态，已结算、未结算
  3. 枚举：completed/uncompleted
  4. statType
  5. 含义：筛选时间类型
  6. 枚举：payTime/deliveryTime/receiptConfirmationTime
  7. sellingRegion
  8. 含义：卖家地区
  9. 枚举：AEG\AER
  10. orderType
  11. 含义：订单类型
  12. 枚举：SEMI_CHOICE_SELF/POP
  13. **出参**



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"data": {

"total_number": 1,

"order_detail": [

{

"settled_amount": 2,

"order_amount": 2,

"unsettled_amount": 0,

"payment_time": 1715241034560,

"product_info": {

"sku_desc": "[{\"valueId\":200005100,\"valueText\":\"Coffee\",\"propertyName\":\"Color\",\"isCustom\":false,\"propertyId\":14,\"order\":2},{\"valueId\":203372089,\"valueText\":\"Poland\",\"propertyName\":\"Ships From\",\"isCustom\":false,\"propertyId\":200007763,\"order\":1}]",

"quantity": 2,

"product_id": "1005006959389131",

"product_title": "Test_pl_product001"

},

"currency": "PLN",

"fee_type": "goods",

"delivery_time": 1716532883054,

"refund_amount_before_settlement": 0,

"order_id": "3035233020098002",

"receipt_confirmation_time": 1718433740860,

"unSettledReason": "other"

}

]

},

"success": true

},

"request_id": "21413a6d17352202895496422"

}

  


**4.解释：**

settled_amount：已结算金额

order_amount：订单金额

unsettled_amount：未结算金额

refund_amount_before_settlement：结算前退款（售中退）

receipt_confirmation_time：确认收货时间

delivery_time：发货时间

unSettledReason: 未结算原因

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1740110145603__gUeG.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1740110164402__GdNp.png)
