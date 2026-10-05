# 【平台物流项目】AI运费模板-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2865
- **Section**: All Announcements
- **docId**: 2865
- **Author**: WB607948
- **Last modified**: 2026-07-30 17:29:44
- **Views**: 11732

---

#### 【平台物流项目】AI运费模板-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

背景：

  1. 基于跨境平台物流升级，平台希望基于已有的运费模板功能做迭代升级，提升商家在商品定价&运费模板配置上的复杂度
  2. 核心解决痛点：①运费模板配置线路多而杂。②运费模板配置繁琐，理解成本高。③运费不可见



价值：

  1. AI运费模板，跟老运费模板的最大区别是，老运费模板需要通过Excel计算好运费，再手动导入后台，而AI运费模板是根据商家输入的一系列基础信息，通过** _AI智能_**** _推荐线路、计算是否包邮/外露运费数额，以及计算好区域零售价_** 。
  2. 并且AI运费模板，将提前验证每个SKU，在希望售卖的目的国/区域是否可达，且运费将按照SKU的件重尺计算并展示给买家。具



# 2、时间节奏

2.1、项目范围：跨境pop、ship from 仅CN、填写了SKU维度件重尺&属性&货值

2.2、AE卖家工作台上线时间：3月5日开始灰测

2.3、ISV灰测逻辑：

灰测逻辑：

  1. 测试节奏ISV需在3月8日前提供愿意配合的真实商家cnid给到平台技术进行加白，加白后才能进行功能测试（3月12日开始328大促封网）；
  2. 正式切换节奏：ISV正式切换需在web端全量放量以后，预估时间4月20日，且需有开关能控制ISV按批次切换；
  3. 预计4月20日会强制发品使用AI运费模版（老模版口子会下线），故请isv在4月20日完成接口对接，避免后序影响新品发品；



以下是按时间顺序整理的项目时间轴：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

3月*日 ➤ 开始宣讲

│

3月5日 ➤ 平台Web端APL运费模板上线

│

3月5日 ➤ OpenAPI发布上线

│

3月10日 ➤ ISV提供真实商家cnid测试

│

3月10日 ➤ 328大促封网（系统限制变更）

│

4月20日 ➤ ISV改造完成，具备正式切换条件

2.4、ISV如果不改造对商家的影响：

  1. 如上线出现未知异常，是否能切换回原有版本：
  2. 商家使用AI运费模版的必要条件：Global价格、货值、SKU属性需必填；



2.5、产品流程变更介绍：

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761208921-72c1c4bd-7d05-4f4c-a49e-b3815f24e39f.png)

# 3、API及改动点

## 3.1业务流程图

### 3.1.1 商品发布/编辑场景

***AI运费模板为SKU维度，同一个AI运费模板无法在多个item，或者多个sku之间共用，即一个sku AI运费模板id只能绑定一个商品的一个sku；**

***因此商品发布/编辑场景，若希望使用AI运费模板，那么需要针对该商品的sku分别进行AI运费模板的推荐、采纳，无法使用已有模板；**

***对于商品存储模型来说，item维度的运费模板id字段不变，新增sku维度的运费模板id字段（详见商品保存API）；**

***ISV链路平台会控制灰度节奏，因此需要先调用**

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/jpeg/21756395/1772761208903-5ae76663-c8f4-4c3e-8862-b3e1bd36eb91.jpeg)

###  3.1.2 商品物流任务采纳场景

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/jpeg/21756395/1772761208965-63399adf-bd29-451a-845e-b4eac4e4006e.jpeg)

## 3.2 AI运费模板相关商家端Demo

**上述流程图中关键节点在WEB端的示例如下表格所示：**

**流程节点**| **关键节点**| **WEB端示例**| **ISV链路依赖的API**  
---|---|---|---  
商品发布/编辑| 商品关键必填信息填写完成后，出现AI运费模板生成的入口| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761208963-87ec4abc-d1bc-439d-a3a8-279b1b033c88.png)| 无  
AI运费模板推荐第一步-商家偏好设置| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761208911-e5b4611c-648f-46e7-a654-da63053cab58.png)| AI运费模版商家偏好信息查询APIaliexpress.freight.redefining.querySellerIntentionISV链路目前只提供偏好查询能力，若希望支持商家修改，请引导至WEB操作  
AI运费模板推荐第二步-AI运费模板推荐| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761213295-46591c4e-87da-417e-88db-9c2809b66f3e.png)| SKU维度AI运费模板推荐生成API（场景一、二）aliexpress.freight.redefining.recommendFreightTemplate  
AI运费模板推荐第三步-AI运费模板采纳| AI运费模板采纳APIaliexpress.freight.redefining.createFreightTemplate  
AI运费模板推荐第三步-AI运费模板采纳，需要确认部分3PL平台价卡，弹框提供商家确认，确认后继续完成模板采纳| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761213475-bceeaea5-974e-406d-9c62-14d8407f36e7.png)  
AI运费模板推荐第四步-价格诊断(这一步非必须)| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761213798-c2b0d169-6a26-4cb0-8992-701a6a8f26f1.png)|   
  
AI运费模板推荐第四步-采纳|   
aliexpress.product.freight.task.finish  
  
  
物流运费诊断任务| 运费任务渲染| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761214225-847a41b9-9604-4602-b2f3-ea01e7f28ed8.png)| 商品任务相关API，参考商品任务对应文档  
AI运费模板推荐结果渲染| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761222702-398b9ae3-f26f-4512-862d-6ce743e4c55b.png)| SKU维度AI运费模板推荐生成API（场景三）aliexpress.freight.redefining.recommendFreightTemplate  
AI运费模板采纳| AI运费模板采纳APIaliexpress.freight.redefining.createFreightTemplate  
价格诊断(非必须)| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761222300-6eb61542-e898-4e67-bfe8-f8778608eaf5.png)![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761222431-1c0e296e-aff0-4c98-9d5e-1c61512e4247.png)| 价格诊断相关API，参考对应文档aliexpress.product.freight.price.detail  
运费诊断任务采纳| 完成运费任务API（货值、价格、运费模板回填到IC，必须调用该接口完成任务）aliexpress.product.freight.task.finish  
  
## 3.3 API介绍

### 3.3.1 整体介绍

#### 3.3.1.1 **表达域**

**序号**| **API名称**| **path**| **url**| **改动点**| **特别说明**  
---|---|---|---|---|---  
1| 查询是否在ISV灰度范围内| aliexpress.freight.redefining.queryInIsvGray| [https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.queryInIsvGray&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.queryInIsvGray&methodType=GET/POST)| 【新增API】，支持通过sellerId查询是否在ISV灰度范围内所有AI运费模板的操作请先查询是否在灰度范围内|   
  
2| AI运费模版商家偏好信息查询| aliexpress.freight.redefining.querySellerIntention| [https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.querySellerIntention&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.querySellerIntention&methodType=GET/POST)| 【新增API】，支持通过sellerId查询商家偏好信息，信息包含：1.商家店铺维度偏好查询2.商家偏好模板列表查询3.商家偏好模板详细信息查询入参：sellerId出参：1、店铺维度偏好线路、不发货目的地（一键屏蔽国家）、不使用线路2、商家设置的所有偏好模板列表3、偏好模板详情| 作为商家全局维度的偏好信息，查询后作为推荐接口的入参传入，否则推荐接口无法消费到商家的偏好意向信息  
3| SKU维度AI运费模板推荐生成| aliexpress.freight.redefining.recommendFreightTemplate| [https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.recommendFreightTemplate&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.recommendFreightTemplate&methodType=GET/POST)| 【新增API】，根据sku维度信息生成推荐的AI运费模版。支持三种不同的场景：1.（对应web端商品发布重新进行AI运费模板诊断的入参）商品发布/编辑场景，支持全量重新推荐（不支持局部更新之类的）2.（对应商品列表页）商品物流巡检任务「去升级」场景，需要传入巡检任务id3.商品发布/编辑页面的AI运费模板详情查看入参：sku维度必要信息（具体看接口详细说明）出参：1、推荐的运费模板结果2、推荐的区域零售价、global价结果| 1、支持sku维度AI运费模板生成，sku数量暂时不能超过50个2、特别说明：AI运费模板推荐生成的前置必要条件：sku维度件重尺、物流属性、货值、美国税标选择商家必须完成填写以上场景若任一一项发生变化（包括sku新增）要求商家必须重新生成，否则会影响最终AI运费模板的可达性，或者商品保存的成功率3、入参校验规则说明（见接口详细说明）4、出入参说明（见接口详细说明）5、接口错误码说明（见接口详细说明）6、推荐返回的AI推荐基础零售价(algoGlobalPrice)、AI推荐区域零售价(algoPrice)如果不为空需要主动回写一下IC。需要回写IC的场景：a、价格诊断后完成运费任务。（调用aliexpress.product.freight.task.finish）b、商品发布\编辑提交（等效于商品发布页面采纳后前端会把推荐基础零售价、推荐区域零售价重新写入页面后，点提交按钮）e、AI推荐基础零售价（algoGlobalPrice）对应商品接口的product_price；多属性产品则填入sku_price中f、AI推荐区域零售价（algoPrice）对应商品接口的aeop_national_quote_configuration  
4| AI运费模板采纳| aliexpress.freight.redefining.createFreightTemplate| [https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.createFreightTemplate&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.createFreightTemplate&methodType=POST)| 【新增API】，根据传入的AI运费模版信息进行AI运费模版的创建入参：运费模板相关信息出参：1、AI运费模板采纳结果2、item维度、sku维度AI运费模板id| 采纳接口响应有以下几种类型1.类型一：返回创建的AI运费模板id及对应的skuUniqueKeyForISV（用于正确匹配sku及其对应的运费模板id），说明采纳成功可正常使用2.类型二：回参包含needConfirmRateCardDeliveryList字段信息，代表当前采纳的结果中部分3PL线路需要商家确认价卡，ISV链路中需要将该信息提示给商家，并由商家确认后（意味着采纳AI运费模板的同时确认使用平台价卡），再次调用采纳接口，并将该信息作为入参传入3.类型三：采纳失败，根据错误码即可分析原因  
  
#### **3.3.1.2 商品域**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 查询价格诊断任务详情| aliexpress.product.price.task.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.task.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.task.detail&methodType=GET/POST)| 【新增API】通过任务 ID 查询价格任务详情  
2| 实时计算外露运费计费规则| aliexpress.product.price.line.calculate| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.line.calculate&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.line.calculate&methodType=GET/POST)| 【新增API】根据线路的运费成本外露运费实时计算外露运费规则  
3| 完成价格任务| aliexpress.product.price.task.finish| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.task.finish&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.price.task.finish&methodType=POST)| 【新增API】将商家填写的运费、区域价等信息写入到商品并完成任务  
4| 实时价格诊断| aliexpress.product.freight.price.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.price.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.price.detail&methodType=GET/POST)| 【新增API】将第二步商家填写货值、区域价以及第二步生成的 AI 运费模板传入在实时的进行价格诊断  
5| 更新运费模板线路外露运费| aliexpress.product.freight.price.save| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.price.save&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.price.save&methodType=GET/POST)| 【新增API】如果价格诊断有数据，商家可以继续调整外露运费，则通过此接口更新外露运费。  
6| 完成运费模板任务| aliexpress.product.freight.task.finish| [https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.task.finish&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.freight.task.finish&methodType=POST)| 【新增API】完成运费模板商品任务，将 运费模板 ID、商家填写的货值、区域价、运费等信息传入。  
7| 商品发布(新接口)| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
8| 商品编辑(新接口)| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
9| 商品信息查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
10| 商品编辑(老接口)| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
11| 商品发布(老接口)| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
12| 商品信息查询| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
13| 半托管一阶段新发| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
14| 半托管一阶段草稿编辑| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 【存量API】 使用AI 模板时，新增 SKU 维度运费模板 ID  
  
### 3.3.2 分API详细介绍

#### 3.3.2.0 ISV商家灰度查询

  1. 接口路径：aliexpress.freight.redefining.queryInIsvGray
  2. 入参：



序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
  
  1. 详细范例如下：
  2. 出参：



序号| 名称|   
|   
| 字段类型| 描述| 特别说明  
---|---|---|---|---|---|---  
1| data|   
|   
| Boolean| 是否在ISV灰度范围内|   
  
  
  1. 详细范例如下：



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_queryInIsvGray_response": {

"data": true,

"success": true,

"request_id": "21012d8417724274598641856",

"_trace_id_": "21365ef417724274596948887e05ad"

}

}

#### 3.3.2.1 商家偏好信息查询

  1. 接口路径：aliexpress.freight.redefining.querySellerIntention
  2. 入参：



序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
  
  1. 详细范例如下：



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"sellerId": 200042360

}

]

  1. 出参：



序号| 名称|   
|   
| 字段类型| 描述| 特别说明  
---|---|---|---|---|---|---  
1| sellerWideFreightRuleRsp|   
|   
| SellerWideFreightRuleRspDTO| 一键屏蔽数据，主要是屏蔽目的地| 店铺全局维度数据  
2|   
| blockCountries|   
| List<String>| 屏蔽的国家列表| 店铺全局维度数据，sellerWideFreightRuleRsp对象字段  
3|   
| newDestinationRule|   
| String| 屏蔽规则，目前都是固定值UNREACHABLE  
4| sellerIntentionRsp|   
|   
| SellerIntentionRspDTO| 商家偏好数据对象|   
  
5|   
| recommendOptionList|   
| List<String>| 使用线路（推荐线路）| 店铺全局维度数据,sellerIntentionRsp对象字段  
6|   
| notRecommendOptionList|   
| List<String>| 不使用线路（不做ai推荐线路）| 店铺全局维度数据,sellerIntentionRsp对象字段  
7|   
| categoryIntentionTempList|   
| List<CategoryIntentionTempVO>| 品类AI运费偏好设置List| 品类维度数据,sellerIntentionRsp对象字段  
8|   
|   
| noShippingCountryList| List<String>| 不发货国list| 品类维度数据,CategoryIntentionTempVO对象内的字段  
9|   
|   
| benchmarkCountryList| List<String>| 基准国list  
10|   
|   
| freeShippingCountryList| List<String>| 包邮国list  
11|   
|   
| tempId| Long| 运费偏好模版id  
12|   
|   
| tempName| String| 运费偏好模版名称  
  
  1. 详细范例如下：



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

"sellerWideFreightRuleRsp": {

"features": null,

"sellerId": 200042360,

"id": 7,

"ownerId": 0,

"class": "com.aliexpress.global.merchant.freight.model.web.response.SellerWideFreightRuleRspDTO",

"blockCountries": [

"AF"

],

"newDestinationRule": "UNREACHABLE",

"status": 1

},

"sellerIntentionRsp": {

"currencyTransformTag": null,

"categoryIntentionTempList": [

{

"noShippingCountryList": [

"IR",

"IL"

],

"tempName": "默认品类偏好模版",

"benchmarkCountryList": [

"UK",

"CH"

],

"freeShippingCountryList": [

"CH",

"UK"

],

"tempId": 220001,

"class": "com.aliexpress.global.merchant.freight.model.web.vo.CategoryIntentionTempVO"

},

{

"noShippingCountryList": [

"BJ",

"ASC"

],

"tempName": "默认品类偏好模版2",

"benchmarkCountryList": [

"AF",

"AM"

],

"freeShippingCountryList": [

"BO",

"BR"

],

"tempId": 242055,

"class": "com.aliexpress.global.merchant.freight.model.web.vo.CategoryIntentionTempVO"

}

],

"notRecommendOptionList": [

"AE_360LION_STANDARD"

],

"class": "com.aliexpress.global.merchant.freight.model.web.response.SellerIntentionRspDTO",

"recommendOptionList": [

"CAINIAO_EXPEDITED_ECONOMY",

"HRBC_SSG_STANDARD"

]

},

"class": "com.aliexpress.global.merchant.freight.isv.model.response.SellerIntentionISVRspDTO"

},

"success": true,

"errorCode": null,

"error": null,

"type": null,

"class": "com.aliexpress.global.dada.result.DadaResponse"

}

常见错误码： 查询结果为空

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": null,

"success": false,

"errorCode": "QUERY_RESULT_EMPTY_BIZ_ERROR",

"error": "",

"type": null,

"class": "com.aliexpress.global.dada.result.DadaResponse"

}

#### 3.3.2.2 AI运费模版推荐

  1. 接口路径：aliexpress.freight.redefining.recommendFreightTemplate
  2. 接口说明：该接口通过传入不同的参数，支持三种场景下的返回，分别是：
  3. 1.【发布/编辑商品场景下推荐生成AI运费模板模版内容】（对应web端商品发布重新进行AI运费模板诊断的入参）商品发布/编辑场景，支持全量重新推荐（不支持局部更新之类的） 
  4. 2.【商品任务列表页，物流任务打开渲染AI模版内容】（对应商品列表页）物流巡检任务升级场景，需要传入巡检任务id 
  5. 3.【已采纳AI运费模板详情查询】商品发布/编辑页面的AI运费模板查看 



##### 入参

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
2| freightItemDTO| String|   
| 商品信息数据传输对象,包含商品ID、类目信息、SKU信息等商品相关数据| 具体对象结构见下面freightItemDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输  
3| sellerIntentionDTO| String|   
| 卖家意图数据传输对象，包含卖家的物流偏好设置，基准国家列表，包邮国家列表，不发货国家| 具体对象结构见下面sellerIntentionDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输  
4| scenarioBehaviorInfoDTO| String|   
| 场景行为信息数据传输对象，包含当前场景信息、商家操作类型以及操作详情等上下文信息| 具体对象结构见下面scenarioBehaviorInfoDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输  
5| compressFlag| String| 是| 是否压缩，isv场景要求必须压缩| 写死传"true"  
6| compressedData| String| 是| 压缩后的数据 ，压缩的字段： 1.scenarioBehaviorInfoDTO （必传）2.sellerIntentionDTO （必传）3.freightItemDTO （必传）| 压缩算法：URL编码->Gzip压缩->Base64  
  
  
###### freightItemDTO对象说明（组装好数据后转成JSONString传输，不需要直接传入，放在compressedData中传输）

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| itemId| Long| 是| 商品ID，唯一标识一个商品|   
  
2| cateIds| List<String>| 是| 商品类目ID列表，表示商品所属的类目层级路径 ,从一级类目到叶子类目的完整路径（商品编辑/发布场景必传）|   
  
3| freightId| String| 是| 当前商品绑定的item维度的运费模版id| item维度运费模版id  
4| regionalPricingCountries| Set<String>| 是| 商家选择的可区域定价国家列表 ,表示在哪些国家支持区域定价策略（商品编辑/发布场景必传）|   
  
5| semiChoiceCountries| Set<String>|   
| 当前商品选择的半托管国家列表,表示在哪些国家采用半托管模式进行物流配送|   
  
6| taxType| String| 是| 税类型，3pl代表含税，4pl代表不含税（商品编辑/发布场景必传）| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761222981-099b0d60-69aa-4ef7-95b1-5800ba6da5d1.png)  
7| skuList| List<FreightSkuDTO>| 是| SKU列表，包含该商品下所有SKU的详细信息 ， 每个SKU包含物流属性、尺寸、重量等信息（商品编辑/发布场景必传）| sku数量不能超过50个，FreightSkuDTO具体结构见下面FreightSkuDTO的接口说明  
  
**FreightSkuDTO对象说明**

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| skuId|   
| Long| 是| SKU ID，唯一标识一个SKU|   
  
2| skuName|   
| String|   
| sku名称|   
  
3| length|   
| String| 是| 长度，单位：厘米(cm)|   
  
4| width|   
| String| 是| 宽度，单位：厘米(cm)|   
  
5| height|   
| String| 是| 高度，单位：厘米(cm)|   
  
6| weight|   
| String| 是| 重量，单位：千克(kg)|   
  
7| propertyDTOList|   
| List<PropertyDTO>| 是| 销售属性list| List里的pid不能重复  
8|   
| pid| Long| 是| 属性ID| PropertyDTO对象内的字段  
9|   
| vid| Long| 是| 属性值ID  
10|   
| pText| String|   
| 属性名  
11|   
| vText| String|   
| 属性值  
12|   
| alias| String|   
| 属性值别名  
13| logisticsAttribute|   
| List<String>| 是| 物流属性列表|   
  
14| shipFrom|   
| String|   
| 发货地，表示SKU的发货地点,通常为国家代码|   
  
15| currencyCode|   
| String|   
| 币种|   
  
16| regionPriceList|   
| List<RegionPriceDTO>|   
| 区域价格列表，根据不同地区设置不同的价格|   
  
17|   
| country| String|   
| 国家| RegionPriceDTO对象内的字段  
18|   
| price| BigDecimal|   
| 区域价格  
19| skuCargoPrice|   
| String| 是| SKU货值，用于计算运费时的风险保障费用| 单位元  
20| globalPrice|   
| String| 是| 全球统一价格| 单位元，范例里的globalPrice是对象结构，包含了amount（价格）和currencyCode（币种），这边入参传入的时候只需要关注价格，用String就行  
  
###### sellerIntentionDTO对象说明**（组装好数据后转成JSONString传输，****不需要直接传入，放在compressedData中传输****）**

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| globalBlackShippingCountry| List<String>|   
| 一键屏蔽国家列表,这些国家将被完全屏蔽，不提供物流服务| 通过偏好接口获取，可能为空如果不为空必传，为空就传空按偏好接口的返回传就行  
2| globalPreferDeliveryOption| List<String>|   
| 偏好物流解决方案列表,优先推荐给卖家的物流解决方案  
3| globalBlackDeliveryOption| List<String>|   
| 解决方案黑名单,不推荐给卖家的物流解决方案  
4| currentFreeShippingCountries| List<String>|   
| 包邮国家列表,对这些国家提供包邮服务  
5| currentBaseShippingCountry| List<String>|   
| 物流成本计算的基准国家列表,用于计算物流成本时的参考国家列表  
6| currentBlackShippingCountry| List<String>|   
| 当前的不发货国家  
  
###### scenarioBehaviorInfoDTO对象说明**（组装好数据后转成JSONString传输，****不需要直接传入，放在compressedData中传输****）**

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| currentPageScenario| String| 是| 当前页面场景| 1.发布，编辑场景下生成推荐模版内容currentPageScenario必须填入PRODUCT_CREATE（商品创建场景）或者PRODUCT_EDIT（商品编辑场景）currentPopupSource必须填入PRODUCT_PAGE_AI_TEMPLATE_GENtriggerEventType必须填入FULL_REFRESH2.巡检场景下生成推荐模版内容currentPageScenario必须填入PRODUCT_LISTcurrentPopupSource必须填入PRODUCT_LIST_INSPECTION_OPTIMIZEtriggerEventType必须填入FIRST_COMEinspectionTaskId必须不能为空3.作为查询ai运费模版使用currentPageScenario必须填入PRODUCT_CREATE或者PRODUCT_EDITcurrentPopupSource必须填入PRODUCT_VIEW_QUERYtriggerEventType必须填入FIRST_COME  
2| currentPopupSource| String| 是| 当前弹窗来源  
3| triggerEventType| String| 是| 触发事件类型  
4| inspectionTaskId| String|   
| 当前巡检任务id，若是巡检任务渲染的场景则必传  
  
###### 入参范例

 _商品创建创建ai推荐模版调用范例：_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"sellerId": 200042360,

"compressFlag": "true",

"compressedData": "H4sIAAAAAAAAA52YXXPaWAyGf00us+MkS0Ivj+2DcfBX/UESbjyUuMRTilljss3++jUkEPIISnZnOh0iSzrS++pIss9uzLPLy+91UU6fGrcpftpp2ArOrtT6//Zhx2p/TMZN4T4uX/9YP+uYV3+eXVqXxkW32+kY17vfXeNm9/va6J517PbPV7uy9e4+7nxcGEbHuLi4/nLzpXNhdK92essfK69cNvuH7QLZBvruZr6azXami7paFHXz0iZx1MVz+W7c7RiG8eWi++5g76HxLk2LX/vO1j+S8p/irM3zTbxVfT6temPvozJZ1XUxn7xY1WMBuyyx4X06q76NZ1FdTqh7/YdhQHlWzKfN02m9v8vHz6g9bZD/hLtjelSsi2lZzTfJHCVrUq3mTf0igIGrxe8RudnAfcLn4D/73GNxVk3bFMrJUjVNXX5bNcWHdDa/L43LttCv3h7sGbcFb43rafVJXlv1bF7+tSoGBZN4XHTOtzWdPy4mq2VT/czPL87PDxffsvhZWk9Ve6y1AaUslh/jtsHWa/GV8+kR/YPs7KDdc9eMf6UvC2Z7tZjtUbbx0AY5KebjuqzM4mn8XFa1O/9eHe5Sm6vURONpkbzZwH8Uh3ZmpbkVa5VqhLk1rxarRVKtasHF1jpSjs6Vm6faj7zWT+7oAL5aaKbTotbPrcMDefYyz8tj3Yt10j+QcDGbFW2aTWvcYn4w19dOYM7Gkx/JU7lY7Ch5kYSEPqJTnhISCByTKvZIsrjtR8X3oraLWflc1C/hYh20jMJSbuCqMNf3kbbdVNu5tsIg9B9wzlYvirXvZgx9+zRJVWCr2M77Wg2PudgpJQ7T0yzSnU0W6XgbmjR8UMGdDk6EftRa+0k+ul//E5fkIQtaZNqCSI5krnQeDnWcuKMWum1mn0mCOpGKIOp5D+nJlI+D6akwCpOUt950IUmy4CHM8piZvR2gKE96uY5UbGkWp4qVr+8ltpTkUmb36aynbX2fu+wGLdxWgGoQyLxzdhydNIzWWR+Ft+VDJP4K1FGTNV8UhVkc3Utss0h04yhhrhsIBPgnLtWxbrDpSaeaQYvu1bXhuWHwG39vDblXF8XHHnd47HCA766YdGmOl8XJtnlobG3tP9V3VYyIzJACofGVqLNchyQv4wVP6DSiSUQTxfnlkH2HJj3CbVkUMFtNDcVTxE1QIwjMPgXsgSavhitQZ7YDOrWocUsft+yhLolySYNLbl2G7goayFyfqKeeGCS0GdJrRlAVTVLykBKhlNmltxTcsS5ZQh6T+cqdIxECtsKIPkS/ixi6P6SAAPlMPyDbAwrEjiXm7oCoDwjhgIgN5KSlwOSxLNT/tespVqbipTKZnskaEk5NZtMnAJbYVYiZTbq1mGUEwGVB9DPmL5qbw8gc7jI9IaBJjxPVZqhi53BZRC5hv9WirJiex/L26MRj7BaviNgQhiQzo+CBqCZsCGLlTsSCSHYTi7EnMSs+EZsLUYwZWsAaiXglIp7r80bE9OELE447PyCsAc/1iYDH2EeirfKYhE5NVoTiJBJvI0NSk4rpzjhS5j+kScSaicT645G7AXuzJ1AVW0Qk2jezEa8F4m3LF7dXDE3RaQUTJq+ASdBMxi5emizxBkw2LfpIWatarFEjetVsAZl4jyET4utkwlNSCiw6NanhszRvGaktBCQiEfXOS9QjMRbptngRA9FEGHpA+gOxIzHSlJEOmNxIzEgWiC36rPjYQUw1nfqCBl5Vn+n7wofoZSx2j7PLF/uNmLtiJWILFfuvZh9ymItDkB0Wv8NaTxlpQipHYlUV405cIDHcGEfM9AOeIkcKI43Flw0GplhSij6U6Fv0YXIsmwR5KD58MBeLNWaJDZkV1CeEffEKJcqBbcvhLu+IbYAdVnx+8cncnWCfAEXiVYahD8WdE5FSYyDWUvEmJ6YFO12fJndbk4799pn6xv4XMQ1jxTgcAAA="

}

]

解压的数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressFlag": "false",

"freightItemDTO": "{\"cateIds\":[34,201885506,201885807,201885608],\"itemId\":1005011697951083,\"skuList\":[{\"freightId\":null,\"propertyDTOList\":[{\"vid\":85000918,\"pid\":0,\"pText\":\"Size 1\",\"vText\":\"Size 1\"}],\"currencyCode\":\"USD\",\"globalPrice\":\"6.00\",\"length\":\"6.00\",\"width\":\"6.00\",\"height\":\"6.00\",\"weight\":\"6.000\",\"regionPriceList\":[{\"country\":\"US\",\"price\":\"6.00\"},{\"country\":\"UK\",\"price\":\"6.00\"}],\"logisticsAttribute\":[\"2025103\"],\"skuCargoPrice\":\"6.00\",\"skuUniqueKey\":\"dp5-85000918_dpcustom_-1--1\"}],\"semiChoiceCountries\":[],\"regionalPricingCountries\":[\"US\",\"UK\"],\"taxType\":\"3pl\"}",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_CREATE\",\"currentPopupSource\":\"PRODUCT_PAGE_AI_TEMPLATE_GEN\",\"triggerEventType\":\"FULL_REFRESH\"}",

"sellerId": 200042360,

"sellerIntentionDTO": "{\"globalBlackShippingCountry\":[\"OM\",\"ALA\",\"AL\",\"GBA\",\"DZ\"],\"globalPreferDeliveryOption\":[\"CAINIAO_EXPEDITED_ECONOMY\",\"CAINIAO_PREMIUM\",\"CAINIAO_STANDARD_HEAVY\",\"CAINIAO_STANDARD_SG\",\"GES\",\"CAINIAO_SUPER_ECONOMY_SG\",\"YANWEN_ECONOMY\",\"CAINIAO_ECONOMY_SG\",\"EMS_ZX_ZX_US\",\"YUNEXPRESS_PREMIUM\",\"AE_OVERSIZED_STANDARD\",\"CAINIAO_SUPER_ECONOMY\",\"CPAP\",\"FLYT_ECONOMY_SG\",\"YANWEN_STANDARD_SG\",\"LAOPOST\",\"UBI\",\"SUNYOU_RM\",\"YANWEN_AM\",\"SF_EPARCEL\",\"ARAMEX\",\"EMS\",\"E_EMS\",\"DHL\",\"FEDEX_IE\",\"AE_CN_SUPER_ECONOMY_G\",\"YUNEXPRESS_STANDARD_SG\",\"TOPYOU_ECONOMY_SG\",\"CPAM\",\"SUNYOU_ECONOMY_SG\",\"FLYT\",\"FOURPX_RM\",\"UPS\",\"UPSE\",\"FEDEX\",\"SF\",\"CAINIAO_STANDARD\"],\"globalBlackDeliveryOption\":[\"AE_360LION_STANDARD\"],\"currentFreeShippingCountries\":[\"UK\",\"US\"],\"currentBaseShippingCountry\":[\"UK\"],\"currentBlackShippingCountry\":[\"AR\",\"BO\",\"BR\",\"BQ\",\"CL\",\"VE\",\"UY\",\"SR\",\"PE\",\"PY\",\"AN\",\"GF\",\"GY\",\"FK\",\"CC\",\"CO\",\"EC\",\"AF\",\"AM\",\"AZ\",\"BH\",\"BD\",\"BT\",\"IO\",\"BN\",\"KH\",\"CN\",\"JO\",\"JP\",\"IL\",\"IR\",\"IQ\",\"ID\",\"IN\",\"GE\",\"HK\",\"TLS\",\"YE\",\"VN\",\"UZ\",\"AE\",\"TM\",\"TH\",\"TR\",\"TJ\",\"TW\",\"SY\",\"LK\",\"QA\",\"SA\",\"SG\",\"PK\",\"PS\",\"PH\",\"MV\",\"MN\",\"MM\",\"NP\",\"KP\",\"OM\",\"MY\",\"KZ\",\"KR\",\"KW\",\"KG\",\"LA\",\"LB\",\"MO\",\"ALA\",\"AL\",\"GBA\",\"AD\",\"AT\",\"BY\",\"BE\",\"BA\",\"BG\",\"HR\",\"CY\",\"CZ\",\"DK\",\"EE\",\"FO\",\"IS\",\"HU\",\"GGY\",\"GR\",\"GI\",\"FI\",\"FR\",\"FX\",\"DE\",\"IE\",\"IM\",\"IT\",\"JEY\",\"KS\",\"LV\",\"LT\",\"LI\",\"CH\",\"SE\",\"VA\",\"UA\",\"YU\",\"SJ\",\"ES\",\"SI\",\"SK\",\"SCT\",\"SRB\",\"SX\",\"SM\",\"RU\",\"NO\",\"PL\",\"PT\",\"MD\",\"RO\",\"MT\",\"MC\",\"MNE\",\"NL\",\"MK\",\"LU\",\"ZW\",\"SC\",\"SL\",\"BV\",\"AQ\",\"US\",\"VI\",\"TC\",\"CW\",\"TT\",\"VC\",\"PA\",\"PR\",\"BLM\",\"KN\",\"LC\",\"MAF\",\"PM\",\"NI\",\"MS\",\"UM\",\"MX\",\"DZ\",\"AO\",\"ASC\",\"BJ\",\"BW\",\"BF\",\"BI\",\"CM\",\"CV\",\"CF\",\"TD\",\"EAZ\",\"ZM\",\"EH\",\"UG\",\"TN\",\"SD\",\"SZ\",\"TZ\",\"CG\",\"BZ\",\"MQ\",\"JM\",\"DM\",\"DO\",\"SV\",\"AU\",\"FJ\",\"CX\",\"CK\",\"NU\",\"NZ\",\"NC\",\"NR\",\"TO\",\"TV\",\"KM\",\"ZR\",\"CI\",\"DJ\",\"EG\",\"GQ\",\"ER\",\"MZ\",\"MA\",\"MU\",\"MR\",\"ML\",\"MW\",\"LY\",\"MG\",\"LR\",\"GW\",\"KE\",\"LS\",\"ET\",\"GA\",\"GM\",\"GH\",\"GN\",\"TG\",\"SO\",\"ZA\",\"SS\",\"SN\",\"ST\",\"SH\",\"RW\",\"NA\",\"NE\",\"NG\",\"RE\",\"AS\",\"AI\",\"AG\",\"AW\",\"BS\",\"BB\",\"BM\",\"VG\",\"CA\",\"CU\",\"CR\",\"KY\",\"HT\",\"HN\",\"GT\",\"GD\",\"GP\",\"GL\",\"PF\",\"YT\",\"MH\",\"WS\",\"SB\",\"PG\",\"PN\",\"VU\",\"MP\",\"GU\",\"KI\",\"FM\",\"TF\",\"TK\",\"HM\",\"WF\"]}"

}

]

_商品编辑场景ai推荐模版调用范例：_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"sellerId": 200042360,

"compressFlag": "true",

"compressedData": "H4sIAAAAAAAAALVaW1PiWBD+NT5NORUuAX3M5QCRJGRyQeUlxeAZTA0SNgR32F+/B7mI3wfqbsWqKYdq+nS6v+7Tt3DRNi/q9aWczWThzEs5L7N8bscDRbxoGJu/ikG31IfpLP85npmz8eR39JgtFtl8auWreVmst99v2PUd78Db0erW9oPhGkQBQtdEFnu0I+j2gbbVIijkL1nYcpY9y2I9WGyUZi0sw/EdY5CKu0DYTizsVFgDf+Ddw3P2fEEoPCdB1fffRrHh20Zopz1hDM+JODBFXTRPROfOJIEI96rxwXvDvxX+B6qfPS28KB3dbf4l+Pz7xFfIhCKKzlhuiHQwFGHkjBR0e8s+YwTyBEYApI57H39o8nkwXWMQDKIYqInpACVK/PtBkoZo2e4BBtKjTioCI7QEBqcRGp64Y2yRkjLN7qGwjrDFXeoIhtvyIRoImVefnUcnHgQbq8/Cq/xBhm+BOntk4y8kDZIwuGNskwARUBS09QUCAv+DS3UuG7zkpI+SgUK30dJcZ+C/I2+yKgqVAjuFlG9zXCaXLDLpo6HRWZHmeCk/TJsHgSfOfyrvGiFoZA6QQBw/EHUM1yE6L8ELHqHQAI8EeMTwMT+i97t4pINwWxYS0FqBHAY+hW6CMQKC2UMC5kATr4ZDqKO1fRRqIccNyrjBHOqgoxx0g4O+dVB1h9yAnush6rFLhQTPDFFqgqAaeCRGP8SIUIzWxTdIuMW4xBBy0Zgf2HNERMBUGKAMyncBqu4NkYAAeWi+j97uI4F6LKq7fUS9jxD2EbE+V1okmPhYDNT/1esZGJkGXioTzTMxhkioidb0EACLehXEzEZ3C6plCICDAdFL0H5Kbl3UrIu9TIcIeKSDFdVGVanncDCIHIT9RlBYoXkuhreLQlzU3cIrQh3CEJ2ZIOEeUY0wIVDLHVGDiN6NLNQ9CjHiI+pcEMUQVfMxRgK8EgE+18MbEaIMj45gufN8hNXH53qIgIu6jyit4mMiFGpiRBhYiWgaGaJrYqruqEeM9g/xSIAxE1D746Lv+pibXUKVuoiA0jdaQ2MBTVse3V4qmpRpyRMmXgETQTNRdxqaLJqA0ZsWyogxVgW1USOUKjAFJDTHoCcifEyET4mRYKFQEzk8DM0b1NQmAjoionjHS9RBx1jobgsvok9JBFX30f0+9UioaYya9tG4EdVIDBCb8iwtOxBTgUI9cgNeVQ/N90gG5TIMdhdrl0f9DdVdaokwhVL/KzAPddGWLoLcxeDvYqzHqGmErhxRq0rlji4QFTfUI0TzfXwKlxTUNKTNBipmYEgZKMOgvIUyTCzLJoI8pMUH2mJhjFnUIWME9RDCHo1QFA6YtrrYy3epG8AMS+sXDz13S95HgAIaZVD1Id050hQ5+tSW0iRH1QIzXQ+P3O6P6PZF2959U68vJ3I+LrLclI/j5ywvnPmv/OSuerc0CcZTGe3O7AQ2diEQhAM7seJ0sxiGh+8P54vVIspXxUSeORsYXZEaThoLL3CNWKRdgYCWRTadykI8K4HxeoGSOonrpqHohOJwEY/M/VXIbPpYOqV8Om3luJTOw5vFVKOpjta12tWVrmutw+crrX343NKujvdLmZLuPBxk1DRN12q1VlurtZq6Xjvw7ZV5ZdU3LM3rZr32au/y98rNluWxSgd1F0W+kEW5Vrac5XnOXuVf1tpKDU1vNFu19tXhEYsjFv2VGss/JaAbZf9I8MfzCbaJXGZH4FvvKqPQu263Typz3Wq/q86P1XheZuX6EypdT+XnNWq0da15UqOmpmmNer35PkydvPj2LB+zyUx+e8of5OwTCs6z1cN/ULFZV7F3UsVG/X3QonI9+4wT/86P9aH96WRtvTLszyTUT+7fLmV05/XvmgbMMzmflo/AV2O+v7MHYqsz2+PL/QK+5glxp/i07w1iLOQ0y+cvxpy9bxPaJL9kfayTixOIHKn2NgJOy6Q9WgUyaQFfgUxakVYgkzY1FcikYaAKPL/A77T7qiKWvkBPejFSgUza6VQgk14DVCCT9nVV2I4tbRUx/wUy6bVCBTJp71qF7Tj+VSCT1pQVyKTNRwUy6b1eBTLpbUkFMmnfXIXtOOdVIJPeA1Wh5xfcTVqJVlHfvyDX0TK7Cjy/oMbRG+OPZR510rN8qtrIbLI0SjXW/lyVxyd3z623m3q9taMfnVVzoTUupvmp1vpEL6zYjwbN7YdaXU0zapZQ/6lhYjPy0Jlknv21kn2Jdj8s9Mu302T6sFDj2uXbqU4RDxPT5dvxSn2lJpXLtwONIk5WyzJ/Si9r6quToC3lU2Y95srqMz8keWXd9uvb8eP9H55Qj0qJhzpOam8oZik46PbRFad+kYo+VUJq2amm0wWlikKpm/osSprULVPLQ/WVGlf+HRWaT/WUEi11b9TKUq2jYezQsRzFTjn+c2K91FjsZ/ntVqlt/wvhnCcV7ykAAA=="

}

]

解压的数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressFlag": "false",

"freightItemDTO": "{\"cateIds\":[34,201885506,201885807,201885608],\"itemId\":1005011670164551,\"freightId\":50164494212,\"skuList\":[{\"propertyDTOList\":[{\"vid\":-1767005346178,\"pid\":5,\"pText\":\"Size\",\"vText\":\"cesi\"},{\"vid\":-1767005608977,\"pid\":967,\"pText\":\"Quantity\",\"vText\":\"9ge\"},{\"vid\":-1767005637504,\"pid\":400032245,\"pText\":\"For vehicle model\",\"vText\":\"niude\"},{\"vid\":-1767005642201,\"pid\":327,\"pText\":\"Style\",\"vText\":\"wode\"}],\"currencyCode\":\"USD\",\"globalPrice\":\"5.00\",\"length\":\"1.00\",\"width\":\"2.00\",\"height\":\"4.00\",\"weight\":\"0.300\",\"regionPriceList\":[{\"country\":\"MA\",\"price\":\"4.00\"},{\"country\":\"SG\",\"price\":\"4.00\"},{\"country\":\"UK\",\"price\":\"4.00\"},{\"country\":\"ID\",\"price\":\"4.00\"},{\"country\":\"FR\",\"price\":\"4.00\"},{\"country\":\"NZ\",\"price\":\"4.00\"},{\"country\":\"UA\",\"price\":\"4.00\"},{\"country\":\"HU\",\"price\":\"4.00\"},{\"country\":\"SA\",\"price\":\"4.00\"},{\"country\":\"BR\",\"price\":\"4.00\"},{\"country\":\"PT\",\"price\":\"4.00\"},{\"country\":\"JP\",\"price\":\"4.00\"},{\"country\":\"LT\",\"price\":\"4.00\"},{\"country\":\"PL\",\"price\":\"4.00\"},{\"country\":\"NL\",\"price\":\"4.00\"},{\"country\":\"TR\",\"price\":\"4.00\"},{\"country\":\"DE\",\"price\":\"4.00\"},{\"country\":\"NO\",\"price\":\"4.00\"},{\"country\":\"RU\",\"price\":\"4.00\"},{\"country\":\"AU\",\"price\":\"4.00\"},{\"country\":\"CO\",\"price\":\"4.00\"},{\"country\":\"MY\",\"price\":\"4.00\"},{\"country\":\"ES\",\"price\":\"4.00\"},{\"country\":\"CH\",\"price\":\"4.00\"},{\"country\":\"KR\",\"price\":\"4.00\"},{\"country\":\"CL\",\"price\":\"4.00\"},{\"country\":\"MX\",\"price\":\"4.00\"},{\"country\":\"IT\",\"price\":\"4.00\"},{\"country\":\"US\",\"price\":\"4.00\"},{\"country\":\"CA\",\"price\":\"4.00\"},{\"country\":\"IL\",\"price\":\"4.00\"}],\"logisticsAttribute\":[\"274526\"],\"skuCargoPrice\":\"2.00\",\"skuId\":\"12000056200201504\",\"skuUniqueKey\":\"dp5--1767005346178_dp967--1767005608977_dp400032245--1767005637504_dp327--1767005642201_dpcustom_-1--1\"}],\"semiChoiceCountries\":[],\"regionalPricingCountries\":[\"ID\",\"ES\",\"FR\",\"BR\",\"US\",\"IL\",\"MX\",\"CL\",\"UA\",\"PL\",\"DE\",\"UK\",\"NL\",\"IT\",\"AU\",\"MY\",\"PT\",\"CH\",\"NZ\",\"LT\",\"NO\",\"HU\",\"SG\",\"CA\",\"RU\",\"KR\",\"JP\",\"SA\",\"CO\",\"MA\",\"TR\"],\"taxType\":\"3pl\"}",

"isvFlag": "true",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_EDIT\",\"currentPopupSource\":\"PRODUCT_PAGE_AI_TEMPLATE_GEN\",\"triggerEventType\":\"FULL_REFRESH\"}",

"sellerId": 200042360,

"sellerIntentionDTO": "{\"globalBlackShippingCountry\":[\"OM\",\"ALA\",\"AL\",\"GBA\",\"DZ\"],\"globalPreferDeliveryOption\":[\"CAINIAO_EXPEDITED_ECONOMY\",\"CAINIAO_PREMIUM\",\"CAINIAO_STANDARD_HEAVY\",\"CAINIAO_STANDARD_SG\",\"GES\",\"CAINIAO_SUPER_ECONOMY_SG\",\"YANWEN_ECONOMY\",\"CAINIAO_ECONOMY_SG\",\"EMS_ZX_ZX_US\",\"YUNEXPRESS_PREMIUM\",\"AE_OVERSIZED_STANDARD\",\"CAINIAO_SUPER_ECONOMY\",\"CPAP\",\"FLYT_ECONOMY_SG\",\"YANWEN_STANDARD_SG\",\"LAOPOST\",\"UBI\",\"SUNYOU_RM\",\"YANWEN_AM\",\"SF_EPARCEL\",\"ARAMEX\",\"EMS\",\"E_EMS\",\"DHL\",\"FEDEX_IE\",\"AE_CN_SUPER_ECONOMY_G\",\"YUNEXPRESS_STANDARD_SG\",\"TOPYOU_ECONOMY_SG\",\"CPAM\",\"SUNYOU_ECONOMY_SG\",\"FLYT\",\"FOURPX_RM\",\"UPS\",\"UPSE\",\"FEDEX\",\"SF\",\"CAINIAO_STANDARD\"],\"globalBlackDeliveryOption\":[\"AE_360LION_STANDARD\"],\"currentFreeShippingCountries\":[\"UK\",\"US\"],\"currentBaseShippingCountry\":[\"UK\"],\"currentBlackShippingCountry\":[\"AR\",\"BO\",\"BR\",\"BQ\",\"CL\",\"VE\",\"UY\",\"SR\",\"PE\",\"PY\",\"AN\",\"GF\",\"GY\",\"FK\",\"CC\",\"CO\",\"EC\",\"AF\",\"AM\",\"AZ\",\"BH\",\"BD\",\"BT\",\"IO\",\"BN\",\"KH\",\"CN\",\"JO\",\"JP\",\"IL\",\"IR\",\"IQ\",\"ID\",\"IN\",\"GE\",\"HK\",\"TLS\",\"YE\",\"VN\",\"UZ\",\"AE\",\"TM\",\"TH\",\"TR\",\"TJ\",\"TW\",\"SY\",\"LK\",\"QA\",\"SA\",\"SG\",\"PK\",\"PS\",\"PH\",\"MV\",\"MN\",\"MM\",\"NP\",\"KP\",\"OM\",\"MY\",\"KZ\",\"KR\",\"KW\",\"KG\",\"LA\",\"LB\",\"MO\",\"ALA\",\"AL\",\"GBA\",\"AD\",\"AT\",\"BY\",\"BE\",\"BA\",\"BG\",\"HR\",\"CY\",\"CZ\",\"DK\",\"EE\",\"FO\",\"IS\",\"HU\",\"GGY\",\"GR\",\"GI\",\"FI\",\"FR\",\"FX\",\"DE\",\"IE\",\"IM\",\"IT\",\"JEY\",\"KS\",\"LV\",\"LT\",\"LI\",\"CH\",\"SE\",\"VA\",\"UA\",\"YU\",\"SJ\",\"ES\",\"SI\",\"SK\",\"SCT\",\"SRB\",\"SX\",\"SM\",\"RU\",\"NO\",\"PL\",\"PT\",\"MD\",\"RO\",\"MT\",\"MC\",\"MNE\",\"NL\",\"MK\",\"LU\",\"ZW\",\"SC\",\"SL\",\"BV\",\"AQ\",\"US\",\"VI\",\"TC\",\"CW\",\"TT\",\"VC\",\"PA\",\"PR\",\"BLM\",\"KN\",\"LC\",\"MAF\",\"PM\",\"NI\",\"MS\",\"UM\",\"MX\",\"DZ\",\"AO\",\"ASC\",\"BJ\",\"BW\",\"BF\",\"BI\",\"CM\",\"CV\",\"CF\",\"TD\",\"EAZ\",\"ZM\",\"EH\",\"UG\",\"TN\",\"SD\",\"SZ\",\"TZ\",\"CG\",\"BZ\",\"MQ\",\"JM\",\"DM\",\"DO\",\"SV\",\"AU\",\"FJ\",\"CX\",\"CK\",\"NU\",\"NZ\",\"NC\",\"NR\",\"TO\",\"TV\",\"KM\",\"ZR\",\"CI\",\"DJ\",\"EG\",\"GQ\",\"ER\",\"MZ\",\"MA\",\"MU\",\"MR\",\"ML\",\"MW\",\"LY\",\"MG\",\"LR\",\"GW\",\"KE\",\"LS\",\"ET\",\"GA\",\"GM\",\"GH\",\"GN\",\"TG\",\"SO\",\"ZA\",\"SS\",\"SN\",\"ST\",\"SH\",\"RW\",\"NA\",\"NE\",\"NG\",\"RE\",\"AS\",\"AI\",\"AG\",\"AW\",\"BS\",\"BB\",\"BM\",\"VG\",\"CA\",\"CU\",\"CR\",\"KY\",\"HT\",\"HN\",\"GT\",\"GD\",\"GP\",\"GL\",\"PF\",\"YT\",\"MH\",\"WS\",\"SB\",\"PG\",\"PN\",\"VU\",\"MP\",\"GU\",\"KI\",\"FM\",\"TF\",\"TK\",\"HM\",\"WF\"]}"

}

]

_物流巡检任务「去升级」调用范例：_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"sellerId": 200042360,

"compressFlag": "true",

"compressedData": "H4sIAAAAAAAAA4VRwW6DMAz9Gu6EjqId19BKkdqCSnbZBUXUDVFpgpJQbX8/I6hUZVS7WI6f37P9EmWbKEkuFpRsPfNwy3mBhWj1MUYEU4pJIzyws5seI5YikEcJnSoKeez8hI4JieM0JmSdxWT9lqZkhh8cdx32yvlXkg5uirZGNUDNoL1V8HK6BamMFl1pVaO0/Lffi2/+00Ow7hyzfF4SV2hAC6vMBlpxV8YyfTHL7gzWgvalkFDNnEC8PBX5J+X1nlU88OFBNv3QV2awTbjYM7dmx6rcUs6KY12UnB3Y1zbQw9OlBLu9o+jCmTt2QhlaHEKe0q6HxqOTXLjrn99M31dxTBZMgq4DtMbjOOSG/kydWf4L1/zEz2cCAAA="

}

]

解压后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressFlag": "false",

"freightItemDTO": "{\"cateIds\":[],\"itemId\":\"1005011670164551\",\"skuList\":[],\"semiChoiceCountries\":[],\"regionalPricingCountries\":[],\"taxType\":\"\"}",

"language": "zh_CN",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_LIST\",\"currentPopupSource\":\"PRODUCT_LIST_INSPECTION_OPTIMIZE\",\"triggerEventType\":\"FIRST_COME\",\"inspectionTaskId\":\"593001\"}",

"sellerId": 200042360,

"sellerIntentionDTO": "{}"

}

]

_采纳后ai模版查看调用范例：_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"sellerId": 200042360,

"compressFlag": "true",

"compressedData": "H4sIAAAAAAAAA41TwW6jMBD9Go6pjIGYHBNgJdRWiQLZPSIKE7BKMGtMd/P3OykBEpNqywGNPW+e37yxDbYxKD1K4EWpQgUnP97ihmGtL39MOh4GWaogzNt+cck5G2pQjxLTYi4hY2wtTWo4Pi57KEfCMB/LTEIcYlJCHYdY1F6OuOH8CYo4Ztorwmw2otr37oW36lbFqHDO0AcTj3vNDGyNFA1IdcaGZ6w3LWSdlFBnZ0/koHEfIl/jLCrxllY7yTMda66elraGrqAuVKkDnwjRcH94/h1Y+enAN+i+wunAShRoDM/atVKSv3UK7k26xJTgzFfmNXHjGw7LS2UhHpoxF4Xw2ezwpuDnMIuxpelSpvuHNYea/+7gGc5aad5kXavEKVmYi8Wgjvl3AuHEvVKgOk90NTYI7X17E1RCwUXdD5bXxX/xKv0bnxu9a7upJiF9G6gigzqVXGygTD+4kGF9FA+f4BFS1Ul4TZuJdsg1oumaCNoWVc5cTHkMp6bCF5yYjKGbru3iM6Q3Wu6uutqlBURXWRrXbr/1D16cePtgHQfaOIbyTzGik7OxD9U/w+BXEj0fksAPY40EfS0KkMEHMj3w8Ee4j/D47WvwwEqoKkADFZaiEbqLPZL5/wBdkegB8gQAAA=="

}

  


##### 出参

序号| 名称|   
|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---|---  
1| itemId|   
|   
| Long| 商品id|   
| 是  
2| freightId|   
|   
| String| item运费模板id|   
| 是  
3| regionalPricingCountries|   
|   
| Set<String>| 可区域定价国家|   
| 是  
4| semiChoiceCountries|   
|   
| Set<String>| 当前商品选择的半托管国家列表,表示在哪些国家采用半托管模式进行物流配送|   
|   
  
5| benefitContext|   
|   
| String| 利益点上下文信息|   
|   
  
6| cateIds|   
|   
| List<String>| 商品类目ID列表，表示商品所属的类目层级路径,从一级类目到叶子类目的完整路径|   
|   
  
7| isBlockEditByItem|   
|   
| Boolean| 商品是否禁编|   
|   
  
8| currencyTransformTag|   
|   
| Boolean| 币种转换标识|   
|   
  
9| sellerIntentionDTO|   
|   
| SellerIntentionDTO| 商家偏好信息| 不一定会有返回，最好重新查询|   
  
10|   
| globalBlackShippingCountry|   
| List<String>| 一键屏蔽国家列表| sellerIntentionDTO对象内的字段|   
  
11|   
| globalPreferDeliveryOption|   
| List<String>| 偏好物流解决方案列表|   
  
12|   
| globalBlackDeliveryOption|   
| List<String>| 解决方案黑名单|   
  
13|   
| currentFreeShippingCountries|   
| List<String>| 包邮国家列表|   
  
14|   
| currentBaseShippingCountry|   
| List<String>| 物流成本计算的基准国家列表|   
  
15|   
| currentBlackShippingCountry|   
| List<String>| 当前的不发货国家|   
  
16| popupBenefitRenderDTO|   
|   
| PopupBenefitRenderDTO| 利益点渲染信息|   
|   
  
17|   
| strategyTextList|   
| List<String>| 策略文案列表| PopupBenefitRenderDTO对象内的字段|   
  
18|   
| resultTextList|   
| List<String>| 结果文案列表|   
  
23|   
| aiSummaryText|   
| String| ai小结文案|   
  
19|   
| indicatorTextList|   
| List<IndicatorText>| 指标文案列表，子模型的list|   
  
20|   
|   
| indexName| String| 指标名称| IndicatorText对象内的字段|   
  
21|   
|   
| indexValue| String| 指标值|   
  
22|   
|   
| subIndexHover| String| 子指标说明|   
  
24| deliveryOptionInfoList|   
|   
| List<DeliveryOptionInfo>| 线路信息|   
| 是  
25|   
| deliveryOption|   
| String| 线路编码| DeliveryOptionInfo对象内的字段| 是  
26|   
| deliveryOptionName|   
| String| 线路名称| 是  
27| destinations|   
|   
| List<Destination>| 国家信息|   
| 是  
28|   
| code|   
| String| 国家编码| Destination对象内的字段| 是  
29|   
| name|   
| String| 国家名称| 是  
30| skuResponseList|   
|   
| List<SkuResponse>| sku列表| SkuResponse对象比较复杂，详细信息见下方SkuResponse对象说明| 是  
31| deliveryVersionMap|   
|   
| Map<String,String>| 线路价卡版本|   
| 是  
32| aplCountryList|   
|   
| apl国家列表| apl国家列表|   
|   
  
33| aplNewFlag|   
|   
| 是否是apl新流程| 是否是apl新流程|   
|   
  
  
###### SkuResponse对象说明

序号| 名称|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---  
1| skuId|   
| String| sku id|   
|   
  
2| skuUniqueKey|   
| String| skuUniqueKey| isv场景中不用关注|   
  
3| skuUniqueKeyForISV|   
| String| ISV场景下的sku唯一键| ISV场景下的sku唯一键，用于ISV做sku运费模板的匹配，生成逻辑：sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接|   
  
4| skuName|   
| String| sku名称|   
|   
  
5| skuFinalUniqueKey|   
| String| sku唯一key，给前端用的唯一键| isv场景中不用关注|   
  
6| freightId|   
| String| sku运费模板id|   
| 是  
7| skuCargoPrice|   
| String| SKU货值|   
|   
  
8| currencyCode|   
| String| 币种|   
|   
  
9| algoGlobalPrice|   
| String| 算法推荐的global价格| 如果该字段不为空，需要回写IC|   
  
10| algoGlobalPriceAiFlag|   
| Boolean| 算法推荐的global价格aiFlag|   
|   
  
11| algoGlobalPriceCalculateProcess|   
| String| 算法推荐的global价格|   
|   
  
12| globalPrice|   
| String| global价格|   
|   
  
13| logisticsAttributeDisplay|   
| String| 物流属性展示|   
|   
  
14| logisticsAttribute|   
| List<String>| 物流属性列表，描述SKU的物流特性,例如：普货、液体、电池等|   
| 是  
15| length|   
| String| 长度|   
| 是  
16| width|   
| String| 宽度|   
| 是  
17| height|   
| String| 高度|   
| 是  
18| weight|   
| String| 重量|   
| 是  
19| currentTemplateInValid|   
| Boolean| 当前模版是否无效,TRUE代表InValid 无效|   
|   
  
20| propertyDTOList|   
| List<PropertyDTO>|   
|   
| 是  
21|   
| pid| Long| 属性ID| PropertyDTO对象内的字段| 是  
22|   
| vid| Long| 属性值ID| 是  
23|   
| pText| String| 属性名|   
  
24|   
| vText| String| 属性值|   
  
25|   
| alias| String| 属性值别名|   
  
26| freightTemplateDetailList|   
| List<AgentFreightTemplateDetailDTO>|   
|   
| 是  
27|   
| id| String| 明细唯一标识|   
| 是  
28|   
| deliveryOptionCode| String| 线路code|   
| 是  
29|   
| deliveryOptionName| String| 线路名称|   
|   
  
30|   
| destination| String| 目的地二字码|   
| 是  
31|   
| destinationName| String| 目的地名称|   
|   
  
32|   
| currency| String| 币种|   
|   
  
33|   
| price| String| 零售价|   
| 是  
34|   
| algoPrice| String| 算法零售价结果，只有可区域定价的国家才会有| 如果该值不空，需要回写IC|   
  
35|   
| algoPriceAiFlag| Boolean| 算法零售价AiFlag|   
|   
  
36|   
| algoPriceCalculateProcess| String| 算法零售价计算过程|   
|   
  
37|   
| customType| String| 算法返回的计费类型STANDARD--标准运费FREE_SHIPPING--包邮|   
|   
  
38|   
| customTypeName| String| 计费类型名称|   
|   
  
39|   
| shippingCost| String| 运费成本，即标准运费结果|   
| 是  
40|   
| shippingFee| String| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税|   
| 是  
41|   
| shippingFeeAiFlag| Boolean| 外漏运费是否aiFlag|   
|   
  
42|   
| reCalculateOverShippingCost| Boolean| 调整浮动比例是否超过物流成本导致调整为物流成本|   
|   
  
43|   
| shippingFeeCalculateProcess| String| 外漏运费计算过程|   
|   
  
44|   
| discountRatio| BigDecimal| 如果customType是标准运费的话，这里可能会有折扣比例，-99到+99之间，有正负之分|   
|   
  
45|   
| discountRatioStr| String| 折扣比例字符串|   
|   
  
46|   
| benchmarkCost| String| 基准值运费成本，即标准运费结果|   
|   
  
47|   
| benchmarkFlag| Boolean| 是否是基准值|   
| 是  
48|   
| benchmarkCountryFlag| Boolean| 是否是基准国家|   
|   
  
49|   
| reachable| Boolean| 是否可达|   
| 是  
50|   
| canReplaceDeliveryCodeList| List<String> | 当前可替换的线路集合|   
|   
  
51|   
| priceReductionReachableFlag| Boolean| 降价可达线路标识|   
| 是  
52|   
| priceReductionReachableRenderStr| String| 降价文案渲染|   
|   
  
53|   
| deliveryLevel| String| 线路等级，可能是apl的等级，可能是gpn的线路等级apl等级：快，中，慢，特慢，OTHERgpn等级：快速，标准，建议，经济，OTHER| 5个等级对应的枚举值为：/** * 快/快速 */FAST,  
/** * 中/标准 */MODERATE,  
/** * 慢/建议 */SLOW,  
/** * 特慢/经济 */SLOWEST,  
/** * 其他/OTHER */OTHER;| 是  
54|   
| deliveryLevelDisplay| String| 线路等级展示文案|   
|   
  
55|   
| deliveryLevelTip| String| 等级下的tips如USD0-2可使用该线路|   
|   
  
56|   
| aplSort| int| 排序|   
|   
  
57|   
| aplRecommendMinDay| Integer| APL推荐最小天数|   
|   
  
58|   
| aplRecommendMaxDay| Integer| APL推荐最大天数|   
|   
  
  
###### 出参范例

商品创建场景ai运费模版推荐出参（对应上述商品创建场景入参）

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_recommendFreightTemplate_response": {

"data": {

"popupBenefitRenderDTO": {

"strategyTextList": [

"「区域定价国家/区域」：已根据货值+SKU维度的运费成本，算出每个区域SKU维度商品售价、物流线路+外露运费，您的定价&成本计算更精准；"

],

"resultTextList": [

"<strong><u>区域定价（活动中的商品，AI运费模板不会为您推荐商品定价，仅为您推荐运费）</u></strong>：已根据您填写的区域售价展示，共2国/区有区域定价；其他已为您推荐2个区域零售价；",

"运费：本次结果共1个国家/区域包邮，您可在SKU维度按目的国/区自由切换是否包邮；",

"线路&可达：此模板的可达性（设置售卖5国/区，实际5个可达），每个SKU每个国家/区域给您推荐了2-4条线路，一条是成本最低线路，其他是体验升级线路，消费者下单时可按需选择；"

],

"indicatorTextList": [

{

"indexName": "运费模板可达目的国/区",

"indexValue": "5个"

},

{

"indexName": "包邮国家/区域数量",

"indexValue": "1个"

}

],

"aiSummaryText": "小结"

},

"regionalPricingCountries": [

"UK",

"US"

],

"aplCountryList": [

"ALL",

"DE",

"NO",

"BE",

"PT",

"JP",

"LT",

"FR",

"NZ",

"UA",

"HU",

"SA",

"BR",

"UK",

"SK",

"US",

"CA",

"IL",

"AE",

"CH",

"KR",

"CL",

"MX",

"IT",

"CO",

"ES",

"AU",

"PE",

"CZ",

"PL",

"RO",

"NL"

],

"destinations": [

{

"code": "XM",

"name": ""

},

{

"code": "UK",

"name": ""

},

{

"code": "PW",

"name": ""

},

{

"code": "NF",

"name": ""

},

{

"code": "IC",

"name": ""

}

],

"cateIds": [

"34",

"201885506",

"201885807",

"201885608"

],

"semiChoiceCountries": [],

"skuResponseList": [

{

"skuUniqueKey": "0_85000918",

"freightTemplateDetailList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "UK",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"aplMaxDay": 18,

"aplMinDay": 12,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_CAINIAO_STANDARD_UK_1770880599573",

"shippingCost": "55.68",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "标准 12-18天",

"curLevelFirstDelivery": true,

"benchmarkFlag": true,

"shippingFeeCalculateProcess": "本线路为基准线路，外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD_HEAVY",

"destination": "UK",

"deliveryLevel": "SLOW",

"aplMaxDay": 52,

"aplMinDay": 46,

"price": "6.00",

"benchmarkCountryFlag": true,

"deliveryLevelTip": "到手价USD 0~8（含）展示此线路",

"id": "1005011697951084_CAINIAO_STANDARD_HEAVY_UK_1770880599573",

"discountRatio": 0.951632,

"shippingCost": "58.51",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "经济 46-52天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-95%",

"shippingFeeCalculateProcess": "外露运费2.83=本线路运费成本58.51-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "2.83",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "UK",

"recommendReasonTag": "NR最低",

"deliveryLevel": "FAST",

"aplMaxDay": 14,

"aplMinDay": 8,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_CAINIAO_PREMIUM_UK_1770880599573",

"discountRatio": 0.763996,

"shippingCost": "72.88",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-76%",

"shippingFeeCalculateProcess": "外露运费17.20=本线路运费成本72.88-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "17.20",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "IC",

"recommendReasonTag": "成本最优",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_CAINIAO_PREMIUM_IC_1770880599573",

"discountRatio": 0.470032,

"shippingCost": "118.46",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-47%",

"shippingFeeCalculateProcess": "外露运费62.78=本线路运费成本118.46-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "62.78",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "NF",

"recommendReasonTag": "成本最优",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_UPSE_NF_1770880599573",

"discountRatio": 0.364469,

"shippingCost": "152.77",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-36%",

"shippingFeeCalculateProcess": "外露运费97.09=本线路运费成本152.77-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "97.09",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "PW",

"recommendReasonTag": "成本最优",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_UPSE_PW_1770880599573",

"discountRatio": 0.364469,

"shippingCost": "152.77",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-36%",

"shippingFeeCalculateProcess": "外露运费97.09=本线路运费成本152.77-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "97.09",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "XM",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "1005011697951084_CAINIAO_STANDARD_XM_1770880599573",

"discountRatio": 0.168014,

"shippingCost": "331.40",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-17%",

"shippingFeeCalculateProcess": "外露运费275.72=本线路运费成本331.40-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "275.72",

"reCalculateOverShippingCost": false

}

],

"algoGlobalPriceCalculateProcess": "基础零售价=（货值6.00 + 基准运费55.68）/（1-类目佣金比例0.090）",

"globalPrice": "6.00",

"length": "6.00",

"weight": "6.000",

"algoGlobalPriceAiFlag": true,

"algoGlobalPrice": "67.78",

"deliverySettingNeedRefresh": false,

"logisticsAttribute": [

"2025103"

],

"propertyDTOList": [

{

"vid": 85000918,

"vText": "Size 1",

"pid": 0,

"pText": "Size 1"

}

],

"skuUniqueKeyForISV": "0_85000918",

"skuFinalUniqueKey": "1005011697951084",

"width": "6.00",

"logisticsAttributeDisplay": "普货",

"skuCargoPrice": "6.00",

"canReplaceCountryDeliveryLevelDetailList": [

{

"deliveryLevel": "MODERATE",

"country": "UK",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UBI",

"destination": "UK",

"deliveryLevel": "MODERATE",

"aplMaxDay": 18,

"aplMinDay": 12,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_UBI_UK_1770880599573",

"discountRatio": 0.919267,

"shippingCost": "60.57",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "标准 12-18天",

"benchmarkFlag": false,

"discountRatioStr": "-92%",

"shippingFeeCalculateProcess": "外露运费4.89=本线路运费成本60.57-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 4,

"customType": "STANDARD",

"shippingFee": "4.89",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

}

]

},

{

"deliveryLevel": "SLOW",

"country": "UK",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CPAP",

"destination": "UK",

"deliveryLevel": "SLOW",

"aplMaxDay": 39,

"aplMinDay": 33,

"price": "6.00",

"benchmarkCountryFlag": true,

"deliveryLevelTip": "到手价USD 0~8（含）展示此线路",

"id": "1005011697951084_CPAP_UK_1770880599573",

"discountRatio": 0.642289,

"shippingCost": "86.69",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "经济 46-52天",

"benchmarkFlag": false,

"discountRatioStr": "-64%",

"shippingFeeCalculateProcess": "外露运费31.01=本线路运费成本86.69-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 3,

"customType": "STANDARD",

"shippingFee": "31.01",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

}

]

},

{

"deliveryLevel": "FAST",

"country": "UK",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "DHL",

"destination": "UK",

"recommendReasonTag": "时效最快",

"deliveryLevel": "FAST",

"aplMaxDay": 11,

"aplMinDay": 5,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_DHL_UK_1770880599573",

"discountRatio": 0.011676,

"shippingCost": "4768.85",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-1%",

"shippingFeeCalculateProcess": "外露运费4713.17=本线路运费成本4768.85-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 2,

"customType": "STANDARD",

"shippingFee": "4713.17",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "FEDEX",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 13,

"aplMinDay": 7,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_FEDEX_UK_1770880599573",

"discountRatio": 0.220725,

"shippingCost": "252.26",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-22%",

"shippingFeeCalculateProcess": "外露运费196.58=本线路运费成本252.26-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 4,

"customType": "STANDARD",

"shippingFee": "196.58",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 13,

"aplMinDay": 7,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_UPS_UK_1770880599573",

"discountRatio": 0.198701,

"shippingCost": "280.22",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-20%",

"shippingFeeCalculateProcess": "外露运费224.54=本线路运费成本280.22-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 5,

"customType": "STANDARD",

"shippingFee": "224.54",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 14,

"aplMinDay": 8,

"price": "6.00",

"benchmarkCountryFlag": true,

"id": "1005011697951084_UPSE_UK_1770880599573",

"discountRatio": 0.271477,

"shippingCost": "205.10",

"algoPrice": "67.78",

"algoPriceAiFlag": true,

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费149.42=本线路运费成本205.10-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 6,

"customType": "STANDARD",

"shippingFee": "149.42",

"reCalculateOverShippingCost": false,

"algoPriceCalculateProcess": "当前目的地被您设为区域定价和包邮，区域零售价67.78=（货值6.00+本目的地第一条线路运费成本55.68）/（1-类目佣金比例0.090）"

}

]

},

{

"deliveryLevel": "FAST",

"country": "PW",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "PW",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_UPS_PW_1770880599573",

"discountRatio": 0.274868,

"shippingCost": "202.57",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费146.89=本线路运费成本202.57-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "146.89",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "FEDEX",

"destination": "PW",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_FEDEX_PW_1770880599573",

"discountRatio": 0.266386,

"shippingCost": "209.02",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费153.34=本线路运费成本209.02-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "153.34",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "FAST",

"country": "NF",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "NF",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "1005011697951084_UPS_NF_1770880599573",

"discountRatio": 0.274868,

"shippingCost": "202.57",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费146.89=本线路运费成本202.57-基准线路运费成本55.68",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "146.89",

"reCalculateOverShippingCost": false

}

]

}

],

"currencyCode": "USD",

"skuId": "1005011697951084",

"height": "6.00"

}

],

"benefitContext": "{\"skuIdToNameMap\":\"\",\"globalRecommendationBenefitModel\":\"null|null|null|1005011697951084|UK|CAINIAO_STANDARD|USD 55.68|null|null|null|null|null|null|null|null\",\"skuBenefitModelList\":[\"1005011697951084|UK|CAINIAO_STANDARD|USD 55.68|USD|IC:118.46,0,0;NF:152.77,0,0;PW:152.77,0,0;UK:55.68,1,1;XM:331.40,0,0\"]}",

"itemId": 1005011697951083,

"deliveryOptionInfoList": [

{

"deliveryOptionName": "无忧物流-标准",

"deliveryOption": "CAINIAO_STANDARD"

},

{

"deliveryOptionName": "无忧物流-优先",

"deliveryOption": "CAINIAO_PREMIUM"

},

{

"deliveryOptionName": "UPS全球快捷",

"deliveryOption": "UPSE"

},

{

"deliveryOptionName": "无忧物流-陆运大件专线",

"deliveryOption": "CAINIAO_STANDARD_HEAVY"

}

],

"deliveryVersionMap": {

"CAINIAO_STANDARD": "202601141768377593527",

"CAINIAO_PREMIUM": "202601121768197223879",

"UPSE": "202602041770210495960",

"CAINIAO_STANDARD_HEAVY": "202601041767507051089"

},

"aplNewFlag": "true"

},

"success": true,

"request_id": "21012d8417708805968023947",

"_trace_id_": "21365ef617708805962178786eefa9"

}

}

商品编辑场景ai运费模版推荐出参（对应上述商品编辑场景入参）

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_recommendFreightTemplate_response": {

"data": {

"regionalPricingCountries": [

"DE",

"NO",

"RU",

"PT",

"JP",

"LT",

"FR",

"UA",

"NZ",

"HU",

"SA",

"BR",

"SG",

"MA",

"UK",

"ID",

"US",

"CA",

"IL",

"CH",

"KR",

"CL",

"MX",

"IT",

"MY",

"CO",

"ES",

"AU",

"PL",

"NL",

"TR"

],

"popupBenefitRenderDTO": {

"strategyTextList": [

"「区域定价国家/区域」：已根据货值+SKU维度的运费成本，算出每个区域SKU维度商品售价、物流线路+外露运费，您的定价&成本计算更精准；"

],

"resultTextList": [

"<strong><u>区域定价（活动中的商品，AI运费模板不会为您推荐商品定价，仅为您推荐运费）</u></strong>：已根据您填写的区域售价展示，共31国/区有区域定价；其他已为您推荐31个区域零售价；",

"运费：本次结果共1个国家/区域包邮，您可在SKU维度按目的国/区自由切换是否包邮；",

"线路&可达：此模板的可达性（设置售卖6国/区，实际6个可达），每个SKU每个国家/区域给您推荐了2-4条线路，一条是成本最低线路，其他是体验升级线路，消费者下单时可按需选择；"

],

"indicatorTextList": [

{

"indexName": "运费模板可达目的国/区",

"indexValue": "6个"

},

{

"indexName": "包邮国家/区域数量",

"indexValue": "1个"

}

],

"aiSummaryText": "小结"

},

"aplCountryList": [

"ALL",

"DE",

"NO",

"BE",

"PT",

"JP",

"LT",

"FR",

"NZ",

"UA",

"HU",

"SA",

"BR",

"UK",

"SK",

"US",

"CA",

"IL",

"AE",

"CH",

"KR",

"CL",

"MX",

"IT",

"CO",

"ES",

"AU",

"PE",

"CZ",

"PL",

"RO",

"NL"

],

"destinations": [

{

"code": "XM",

"name": ""

},

{

"code": "UK",

"name": ""

},

{

"code": "PW",

"name": ""

},

{

"code": "NF",

"name": ""

},

{

"code": "IC",

"name": ""

},

{

"code": "SGS",

"name": ""

}

],

"cateIds": [

"34",

"201885506",

"201885807",

"201885608"

],

"skuResponseList": [

{

"skuUniqueKey": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"freightTemplateDetailList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "UK",

"deliveryLevel": "MODERATE",

"aplMaxDay": 18,

"aplMinDay": 12,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_STANDARD_UK_1770881327774",

"shippingCost": "5.90",

"deliveryLevelDisplay": "标准 12-18天",

"curLevelFirstDelivery": true,

"benchmarkFlag": true,

"shippingFeeCalculateProcess": "本线路为基准线路，外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "UK",

"recommendReasonTag": "NR最低",

"deliveryLevel": "FAST",

"aplMaxDay": 14,

"aplMinDay": 8,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_PREMIUM_UK_1770881327774",

"discountRatio": 0.189772,

"shippingCost": "31.09",

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-19%",

"shippingFeeCalculateProcess": "外露运费25.19=本线路运费成本31.09-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "25.19",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "IC",

"recommendReasonTag": "成本最优",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_PREMIUM_IC_1770881327774",

"discountRatio": 0.169443,

"shippingCost": "34.82",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-17%",

"shippingFeeCalculateProcess": "外露运费28.92=本线路运费成本34.82-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "28.92",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "NF",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_NF_1770881327774",

"discountRatio": 0.466772,

"shippingCost": "12.64",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-47%",

"shippingFeeCalculateProcess": "外露运费6.74=本线路运费成本12.64-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "6.74",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "NF",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_UPS_NF_1770881327774",

"discountRatio": 0.097360,

"shippingCost": "60.60",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-10%",

"shippingFeeCalculateProcess": "外露运费54.70=本线路运费成本60.60-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "54.70",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "PW",

"recommendReasonTag": "成本最优,时效最快,NR最低",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_PW_1770881327774",

"discountRatio": 0.532491,

"shippingCost": "11.08",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-53%",

"shippingFeeCalculateProcess": "外露运费5.18=本线路运费成本11.08-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "5.18",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "FEDEX",

"destination": "PW",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_FEDEX_PW_1770881327774",

"discountRatio": 0.121125,

"shippingCost": "48.71",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-12%",

"shippingFeeCalculateProcess": "外露运费42.81=本线路运费成本48.71-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "42.81",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "SGS",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_SGS_1770881327774",

"discountRatio": 0.493724,

"shippingCost": "11.95",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-49%",

"shippingFeeCalculateProcess": "外露运费6.05=本线路运费成本11.95-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "6.05",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "XM",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_XM_1770881327774",

"discountRatio": 0.466772,

"shippingCost": "12.64",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-47%",

"shippingFeeCalculateProcess": "外露运费6.74=本线路运费成本12.64-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "6.74",

"reCalculateOverShippingCost": false

}

],

"globalPrice": "5.00",

"length": "1.00",

"weight": "0.300",

"deliverySettingNeedRefresh": false,

"skuUniqueKeyForISV": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"logisticsAttribute": [

"274526"

],

"propertyDTOList": [

{

"vid": -1767005346178,

"vText": "cesi",

"pid": 5,

"pText": "Size"

},

{

"vid": -1767005642201,

"vText": "wode",

"pid": 327,

"pText": "Style"

},

{

"vid": -1767005608977,

"vText": "9ge",

"pid": 967,

"pText": "Quantity"

},

{

"vid": -1767005637504,

"vText": "niude",

"pid": 400032245,

"pText": "For vehicle model"

}

],

"skuFinalUniqueKey": "12000056200201504",

"width": "2.00",

"logisticsAttributeDisplay": "内电",

"canReplaceCountryDeliveryLevelDetailList": [

{

"deliveryLevel": "MODERATE",

"country": "XM",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SUNYOU_RM",

"destination": "XM",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_SUNYOU_RM_XM_1770881327774",

"discountRatio": 0.266005,

"shippingCost": "22.18",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费16.28=本线路运费成本22.18-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "16.28",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "MODERATE",

"country": "UK",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UBI",

"destination": "UK",

"recommendReasonTag": "成本最优",

"deliveryLevel": "MODERATE",

"aplMaxDay": 18,

"aplMinDay": 12,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_UBI_UK_1770881327774",

"shippingCost": "5.29",

"deliveryLevelDisplay": "标准 12-18天",

"benchmarkFlag": false,

"shippingFeeCalculateProcess": "本线路成本低于基准线路，外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 4,

"customType": "FREE_SHIPPING",

"shippingFee": "0",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "FAST",

"country": "UK",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "DHL",

"destination": "UK",

"recommendReasonTag": "时效最快",

"deliveryLevel": "FAST",

"aplMaxDay": 11,

"aplMinDay": 5,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_DHL_UK_1770881327774",

"discountRatio": 0.024807,

"shippingCost": "237.84",

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-2%",

"shippingFeeCalculateProcess": "外露运费231.94=本线路运费成本237.84-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 2,

"customType": "STANDARD",

"shippingFee": "231.94",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "FEDEX",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 13,

"aplMinDay": 7,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_FEDEX_UK_1770881327774",

"discountRatio": 0.091815,

"shippingCost": "64.26",

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-9%",

"shippingFeeCalculateProcess": "外露运费58.36=本线路运费成本64.26-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 4,

"customType": "STANDARD",

"shippingFee": "58.36",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 13,

"aplMinDay": 7,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_UPS_UK_1770881327774",

"discountRatio": 0.082819,

"shippingCost": "71.24",

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-8%",

"shippingFeeCalculateProcess": "外露运费65.34=本线路运费成本71.24-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 5,

"customType": "STANDARD",

"shippingFee": "65.34",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "UK",

"deliveryLevel": "FAST",

"aplMaxDay": 14,

"aplMinDay": 8,

"price": "4.00",

"benchmarkCountryFlag": true,

"id": "12000056200201504_UPSE_UK_1770881327774",

"discountRatio": 0.076983,

"shippingCost": "76.64",

"deliveryLevelDisplay": "快速 8-14天",

"benchmarkFlag": false,

"discountRatioStr": "-8%",

"shippingFeeCalculateProcess": "外露运费70.74=本线路运费成本76.64-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 6,

"customType": "STANDARD",

"shippingFee": "70.74",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "FAST",

"country": "PW",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPS",

"destination": "PW",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_UPS_PW_1770881327774",

"discountRatio": 0.097360,

"shippingCost": "60.60",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-10%",

"shippingFeeCalculateProcess": "外露运费54.70=本线路运费成本60.60-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "54.70",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "PW",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_UPSE_PW_1770881327774",

"discountRatio": 0.095500,

"shippingCost": "61.78",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-10%",

"shippingFeeCalculateProcess": "外露运费55.88=本线路运费成本61.78-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "55.88",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "MODERATE",

"country": "NF",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SUNYOU_RM",

"destination": "NF",

"deliveryLevel": "MODERATE",

"benchmarkCountryFlag": false,

"id": "12000056200201504_SUNYOU_RM_NF_1770881327774",

"discountRatio": 0.266005,

"shippingCost": "22.18",

"deliveryLevelDisplay": "标准",

"benchmarkFlag": false,

"discountRatioStr": "-27%",

"shippingFeeCalculateProcess": "外露运费16.28=本线路运费成本22.18-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "16.28",

"reCalculateOverShippingCost": false

}

]

},

{

"deliveryLevel": "FAST",

"country": "NF",

"freightTemplateDetailDTOList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "UPSE",

"destination": "NF",

"deliveryLevel": "FAST",

"benchmarkCountryFlag": false,

"id": "12000056200201504_UPSE_NF_1770881327774",

"discountRatio": 0.095500,

"shippingCost": "61.78",

"deliveryLevelDisplay": "快速",

"benchmarkFlag": false,

"discountRatioStr": "-10%",

"shippingFeeCalculateProcess": "外露运费55.88=本线路运费成本61.78-基准线路运费成本5.90",

"customTypeName": "",

"reachable": true,

"aplSort": 0,

"customType": "STANDARD",

"shippingFee": "55.88",

"reCalculateOverShippingCost": false

}

]

}

],

"skuCargoPrice": "2.00",

"currencyCode": "USD",

"skuId": "12000056200201504",

"height": "4.00"

}

],

"semiChoiceCountries": [],

"benefitContext": "{\"skuIdToNameMap\":\"\",\"globalRecommendationBenefitModel\":\"null|null|null|12000056200201504|UK|CAINIAO_STANDARD|USD 5.90|null|null|null|null|null|null|null|null\",\"skuBenefitModelList\":[\"12000056200201504|UK|CAINIAO_STANDARD|USD 5.90|USD|IC:34.82,0,0;NF:12.64,0,0;PW:11.08,0,0;SGS:11.95,0,0;UK:5.90,1,0;XM:12.64,0,0\"]}",

"itemId": 1005011670164551,

"freightId": "50164494212",

"isBlockEditByItem": true,

"deliveryOptionInfoList": [

{

"deliveryOptionName": "无忧物流-标准",

"deliveryOption": "CAINIAO_STANDARD"

},

{

"deliveryOptionName": "Fedex IP",

"deliveryOption": "FEDEX"

},

{

"deliveryOptionName": "UPS全球速快",

"deliveryOption": "UPS"

},

{

"deliveryOptionName": "无忧物流-优先",

"deliveryOption": "CAINIAO_PREMIUM"

}

],

"deliveryVersionMap": {

"CAINIAO_STANDARD": "202601141768377593527",

"FEDEX": "202602041770210495909",

"CAINIAO_PREMIUM": "202601121768197223879",

"UPS": "202602041770210495943"

},

"aplNewFlag": "true"

},

"success": true,

"request_id": "21012d8417708813251923948",

"_trace_id_": "2107c42117708813246855696e79f4"

}

}

物流巡检任务「去升级」场景ai运费模版推荐出参（对应上述物流巡检任务「去升级」场景入参）

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_recommendFreightTemplate_response": {

"data": {

"popupBenefitRenderDTO": {

"strategyTextList": [

"升级智能模板，将为您提前验证每个SKU在希望售卖的目的国/区是否可达",

"运费将按照SKU的件重尺计算并展示给买家，<a href=\"https://www.yuque.com/zishu-zehjp/yenlf7/cx8sysuarzdfxsge\" target=\"_blank\" >点此查看全部升级规则</a>"

],

"resultTextList": [

"已为您智能评估SKU维度的线路可达性（按您原模板设置的目的区域），目前可达性较高",

"已为您按照SKU维度计算运费，未来如遇运费成本变更，将通过巡检智能提醒您变更配置"

],

"indicatorTextList": [

{

"indexName": "运费模板可达目的国/区",

"indexValue": "6个"

},

{

"indexName": "包邮国家/区域数量",

"indexValue": "3个"

}

],

"aiSummaryText": "小结：恭喜您，此商品可升级为智能运费模板"

},

"regionalPricingCountries": [

"DE",

"NO",

"RU",

"PT",

"JP",

"LT",

"FR",

"NZ",

"UA",

"HU",

"SA",

"BR",

"MA",

"SG",

"UK",

"ID",

"US",

"CA",

"IL",

"CH",

"KR",

"CL",

"MX",

"IT",

"CO",

"MY",

"ES",

"AU",

"PL",

"NL",

"TR"

],

"aplCountryList": [

"ALL",

"DE",

"NO",

"BE",

"PT",

"JP",

"LT",

"FR",

"NZ",

"UA",

"HU",

"SA",

"BR",

"UK",

"US",

"CA",

"IL",

"AE",

"CH",

"KR",

"CL",

"MX",

"IT",

"CO",

"ES",

"AU",

"PE",

"CZ",

"PL",

"RO",

"NL"

],

"destinations": [

{

"code": "DE",

"name": ""

},

{

"code": "CH",

"name": ""

},

{

"code": "JP",

"name": ""

},

{

"code": "KR",

"name": ""

},

{

"code": "FR",

"name": ""

},

{

"code": "ES",

"name": ""

}

],

"cateIds": [

"34",

"201885506",

"201885807",

"201885608"

],

"semiChoiceCountries": [],

"skuResponseList": [

{

"freightTemplateDetailList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "KR",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_STANDARD_KR_1770883764029",

"shippingCost": "3.82",

"deliveryLevelDisplay": "标准 11-17天",

"curLevelFirstDelivery": true,

"benchmarkFlag": true,

"shippingFeeCalculateProcess": "本线路为基准线路，外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "KR",

"deliveryLevel": "FAST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_PREMIUM_KR_1770883764029",

"discountRatio": 0.234932,

"shippingCost": "16.26",

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-23%",

"shippingFeeCalculateProcess": "外露运费12.44=本线路运费成本16.26-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "12.44",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "CH",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_CH_1770883764029",

"discountRatio": 0.400000,

"shippingCost": "9.55",

"deliveryLevelDisplay": "标准 16-22天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-40%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费5.73=本线路运费成本9.55-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "5.73",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "DE",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_DE_1770883764029",

"discountRatio": 0.555233,

"shippingCost": "6.88",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-56%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费3.06=本线路运费成本6.88-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "3.06",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "DE",

"deliveryLevel": "FAST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_PREMIUM_DE_1770883764029",

"discountRatio": 0.122084,

"shippingCost": "31.29",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-12%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于第一条线路运费>基准路线，因此外露运费27.47=本线路运费成本31.29-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "27.47",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "ES",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_ES_1770883764029",

"discountRatio": 0.610224,

"shippingCost": "6.26",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-61%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费2.44=本线路运费成本6.26-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "2.44",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "ES",

"deliveryLevel": "FAST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_ES_1770883764029",

"discountRatio": 0.580547,

"shippingCost": "6.58",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-58%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于第一条线路运费>基准路线，因此外露运费2.76=本线路运费成本6.58-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 10,

"customType": "STANDARD",

"shippingFee": "2.76",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "GES",

"destination": "FR",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_GES_FR_1770883764029",

"shippingCost": "1.59",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本线路是本目的地第一条线路，且运费≤基准路线，因此外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 3,

"customType": "FREE_SHIPPING",

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "FR",

"deliveryLevel": "FAST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_FR_1770883764029",

"discountRatio": 0.232117,

"shippingCost": "6.85",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-23%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费5.26=本线路运费成本6.85-本目的地第一条线路运费成本1.59",

"customTypeName": "",

"reachable": true,

"aplSort": 9,

"customType": "STANDARD",

"shippingFee": "5.26",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "AE_CN_SUPER_ECONOMY_G",

"destination": "JP",

"deliveryLevel": "SLOWEST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"deliveryLevelTip": "到手价USD 0~5（含）展示此线路",

"id": "12000056200201504_AE_CN_SUPER_ECONOMY_G_JP_1770883764029",

"shippingCost": "3.46",

"deliveryLevelDisplay": "经济 15-21天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本线路是本目的地第一条线路，且运费≤基准路线，因此外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "EMS_ZX_ZX_US",

"destination": "JP",

"deliveryLevel": "MODERATE",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_EMS_ZX_ZX_US_JP_1770883764029",

"discountRatio": 0.779279,

"shippingCost": "4.44",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-78%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费0.98=本线路运费成本4.44-本目的地第一条线路运费成本3.46",

"customTypeName": "",

"reachable": true,

"aplSort": 2,

"customType": "STANDARD",

"shippingFee": "0.98",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "JP",

"deliveryLevel": "FAST",

"price": "4",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_JP_1770883764029",

"discountRatio": 0.905759,

"shippingCost": "3.82",

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-91%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费0.36=本线路运费成本3.82-本目的地第一条线路运费成本3.46",

"customTypeName": "",

"reachable": true,

"aplSort": 8,

"customType": "STANDARD",

"shippingFee": "0.36",

"reCalculateOverShippingCost": false

}

],

"globalPrice": "5",

"length": "1.0",

"weight": "0.3",

"deliverySettingNeedRefresh": true,

"logisticsAttribute": [

"274526"

],

"propertyDTOList": [

{

"vid": -1767005346178,

"vText": "cesi",

"pid": 5,

"pText": "Size"

},

{

"vid": -1767005642201,

"vText": "wode",

"pid": 327,

"pText": "Style"

},

{

"vid": -1767005608977,

"vText": "9ge",

"pid": 967,

"pText": "Quantity"

},

{

"vid": -1767005637504,

"vText": "niude",

"pid": 400032245,

"pText": "For vehicle model"

}

],

"skuUniqueKeyForISV": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"skuFinalUniqueKey": "12000056200201504",

"width": "2.0",

"logisticsAttributeDisplay": "内电",

"skuCargoPrice": "2.00",

"canReplaceCountryDeliveryLevelDetailList": [],

"currencyCode": "USD",

"skuId": "12000056200201504",

"height": "4.0"

}

],

"benefitContext": "{\"skuIdToNameMap\":\"12000056200201504:cesi,9ge,niude,wode\",\"globalRecommendationBenefitModel\":\"null|null|null|null|null|null|null||null|null|null|null|null|null|null\",\"skuBenefitModelList\":[\"12000056200201504|KR|CAINIAO_STANDARD|USD 3.82|USD|CH:9.55,0,0;DE:6.88,0,0;ES:6.26,0,0;FR:1.59,1,0;JP:3.46,1,0;KR:3.82,1,0\"]}",

"itemId": 1005011670164551,

"freightId": "50164494212",

"sellerIntentionDTO": {

"globalBlackDeliveryOption": [

"AE_360LION_STANDARD"

],

"currentBlackShippingCountry": [],

"globalBlackShippingCountry": [

"OM",

"ALA",

"AL",

"GBA",

"DZ"

],

"globalPreferDeliveryOption": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF",

"CAINIAO_STANDARD"

],

"currentBaseShippingCountry": [],

"currentFreeShippingCountries": []

},

"deliveryOptionInfoList": [

{

"deliveryOptionName": "飞特物流",

"deliveryOption": "FLYT"

},

{

"deliveryOptionName": "顺丰国际挂号小包",

"deliveryOption": "SF_EPARCEL"

},

{

"deliveryOptionName": "中国邮政大包",

"deliveryOption": "CPAP"

},

{

"deliveryOptionName": "中国邮政挂号小包",

"deliveryOption": "CPAM"

},

{

"deliveryOptionName": "DHL",

"deliveryOption": "DHL"

},

{

"deliveryOptionName": "E特快",

"deliveryOption": "E_EMS"

},

{

"deliveryOptionName": "通邮特货经济",

"deliveryOption": "TOPYOU_ECONOMY_SG"

},

{

"deliveryOptionName": "UPS全球快捷",

"deliveryOption": "UPSE"

},

{

"deliveryOptionName": "超级经济Global",

"deliveryOption": "AE_CN_SUPER_ECONOMY_G"

},

{

"deliveryOptionName": "顺友特货经济",

"deliveryOption": "SUNYOU_ECONOMY_SG"

},

{

"deliveryOptionName": "递四方专线小包",

"deliveryOption": "FOURPX_RM"

},

{

"deliveryOptionName": "特货经济",

"deliveryOption": "CAINIAO_SUPER_ECONOMY_SG"

},

{

"deliveryOptionName": "燕文航空挂号小包",

"deliveryOption": "YANWEN_AM"

},

{

"deliveryOptionName": "菜鸟专线经济",

"deliveryOption": "CAINIAO_EXPEDITED_ECONOMY"

},

{

"deliveryOptionName": "顺丰速运",

"deliveryOption": "SF"

},

{

"deliveryOptionName": "超级经济-燕文",

"deliveryOption": "YANWEN_ECONOMY"

},

{

"deliveryOptionName": "UPS全球速快",

"deliveryOption": "UPS"

},

{

"deliveryOptionName": "通邮",

"deliveryOption": "LAOPOST"

},

{

"deliveryOptionName": "无忧物流-特货标准",

"deliveryOption": "CAINIAO_STANDARD_SG"

},

{

"deliveryOptionName": "无忧物流-优先",

"deliveryOption": "CAINIAO_PREMIUM"

},

{

"deliveryOptionName": "云途全球标快专线",

"deliveryOption": "YUNEXPRESS_PREMIUM"

},

{

"deliveryOptionName": "中东专线",

"deliveryOption": "ARAMEX"

},

{

"deliveryOptionName": "顺友",

"deliveryOption": "SUNYOU_RM"

},

{

"deliveryOptionName": "UBI",

"deliveryOption": "UBI"

},

{

"deliveryOptionName": "Fedex IP",

"deliveryOption": "FEDEX"

},

{

"deliveryOptionName": "无忧物流-特货特惠",

"deliveryOption": "CAINIAO_ECONOMY_SG"

},

{

"deliveryOptionName": "云途全球特货专线",

"deliveryOption": "YUNEXPRESS_STANDARD_SG"

},

{

"deliveryOptionName": "飞特特货经济",

"deliveryOption": "FLYT_ECONOMY_SG"

},

{

"deliveryOptionName": "EMS",

"deliveryOption": "EMS"

},

{

"deliveryOptionName": "无忧物流-海运大件专线",

"deliveryOption": "AE_OVERSIZED_STANDARD"

},

{

"deliveryOptionName": "无忧物流-陆运大件专线",

"deliveryOption": "CAINIAO_STANDARD_HEAVY"

},

{

"deliveryOptionName": "无忧物流-标准",

"deliveryOption": "CAINIAO_STANDARD"

},

{

"deliveryOptionName": "超级经济",

"deliveryOption": "CAINIAO_SUPER_ECONOMY"

},

{

"deliveryOptionName": "翼速专线",

"deliveryOption": "GES"

},

{

"deliveryOptionName": "e邮宝",

"deliveryOption": "EMS_ZX_ZX_US"

},

{

"deliveryOptionName": "Fedex IE",

"deliveryOption": "FEDEX_IE"

},

{

"deliveryOptionName": "燕文特货挂号",

"deliveryOption": "YANWEN_STANDARD_SG"

}

],

"isBlockEditByItem": true,

"deliveryVersionMap": {

"CAINIAO_STANDARD": "202601141768377593527",

"SF": "202602041770210495926",

"GES": "202512121765531072145",

"CAINIAO_PREMIUM": "202601121768197223879",

"EMS_ZX_ZX_US": "202601271769482362766",

"AE_CN_SUPER_ECONOMY_G": "202601131768297421919"

},

"aplNewFlag": "true"

},

"success": true,

"request_id": "21012d8417708837636603959",

"_trace_id_": "2106d81117708837632617889eb4b7"

}

}

采纳后ai运费模版查看出参范例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_recommendFreightTemplate_response": {

"data": {

"regionalPricingCountries": [

"DE",

"NO",

"RU",

"PT",

"JP",

"LT",

"FR",

"UA",

"NZ",

"HU",

"SA",

"BR",

"SG",

"MA",

"UK",

"ID",

"US",

"CA",

"IL",

"CH",

"KR",

"CL",

"MX",

"IT",

"MY",

"CO",

"ES",

"AU",

"PL",

"NL",

"TR"

],

"aplCountryList": [

"ALL",

"DE",

"NO",

"BE",

"PT",

"JP",

"LT",

"FR",

"NZ",

"UA",

"HU",

"SA",

"BR",

"UK",

"US",

"CA",

"IL",

"AE",

"CH",

"KR",

"CL",

"MX",

"IT",

"CO",

"ES",

"AU",

"PE",

"CZ",

"PL",

"RO",

"NL"

],

"destinations": [

{

"code": "DE",

"name": ""

},

{

"code": "CH",

"name": ""

},

{

"code": "JP",

"name": ""

},

{

"code": "KR",

"name": ""

},

{

"code": "FR",

"name": ""

},

{

"code": "ES",

"name": ""

}

],

"cateIds": [

"34",

"201885506",

"201885807",

"201885608"

],

"skuResponseList": [

{

"skuUniqueKey": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"freightTemplateDetailList": [

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "KR",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_STANDARD_KR_1770882920614",

"shippingCost": "3.82",

"deliveryLevelDisplay": "标准 11-17天",

"curLevelFirstDelivery": true,

"benchmarkFlag": true,

"shippingFeeCalculateProcess": "本线路为基准线路，外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "KR",

"deliveryLevel": "FAST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": true,

"id": "12000056200201504_CAINIAO_PREMIUM_KR_1770882920614",

"discountRatio": 0.234932,

"shippingCost": "16.26",

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-23%",

"shippingFeeCalculateProcess": "外露运费12.44=本线路运费成本16.26-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "12.44",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "CH",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_CH_1770882920614",

"discountRatio": 0.400000,

"shippingCost": "9.55",

"deliveryLevelDisplay": "标准 16-22天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-40%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费5.73=本线路运费成本9.55-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "5.73",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "DE",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_DE_1770882920614",

"discountRatio": 0.555233,

"shippingCost": "6.88",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-56%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费3.06=本线路运费成本6.88-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "3.06",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_PREMIUM",

"destination": "DE",

"deliveryLevel": "FAST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_PREMIUM_DE_1770882920614",

"discountRatio": 0.122084,

"shippingCost": "31.29",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-12%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于第一条线路运费>基准路线，因此外露运费27.47=本线路运费成本31.29-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "27.47",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "CAINIAO_STANDARD",

"destination": "ES",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_CAINIAO_STANDARD_ES_1770882920614",

"discountRatio": 0.610224,

"shippingCost": "6.26",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-61%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本路线作为第一条线路，且运费>基准路线，因此外露运费2.44=本线路运费成本6.26-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "STANDARD",

"curLevelRecommendFlag": true,

"shippingFee": "2.44",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "ES",

"deliveryLevel": "FAST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_ES_1770882920614",

"discountRatio": 0.580547,

"shippingCost": "6.58",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-58%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于第一条线路运费>基准路线，因此外露运费2.76=本线路运费成本6.58-基准线路运费成本3.82",

"customTypeName": "",

"reachable": true,

"aplSort": 10,

"customType": "STANDARD",

"shippingFee": "2.76",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "GES",

"destination": "FR",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_GES_FR_1770882920614",

"shippingCost": "1.59",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本线路是本目的地第一条线路，且运费≤基准路线，因此外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 3,

"customType": "FREE_SHIPPING",

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "FR",

"deliveryLevel": "FAST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_FR_1770882920614",

"discountRatio": 0.232117,

"shippingCost": "6.85",

"deliveryLevelDisplay": "快速 9-15天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-23%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费5.26=本线路运费成本6.85-本目的地第一条线路运费成本1.59",

"customTypeName": "",

"reachable": true,

"aplSort": 9,

"customType": "STANDARD",

"shippingFee": "5.26",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "AE_CN_SUPER_ECONOMY_G",

"destination": "JP",

"deliveryLevel": "SLOWEST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"deliveryLevelTip": "到手价USD 0~5（含）展示此线路",

"benchmarkCountryFlag": false,

"id": "12000056200201504_AE_CN_SUPER_ECONOMY_G_JP_1770882920614",

"shippingCost": "3.46",

"deliveryLevelDisplay": "经济 15-21天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，本线路是本目的地第一条线路，且运费≤基准路线，因此外露运费为0",

"customTypeName": "",

"reachable": true,

"aplSort": 1,

"customType": "FREE_SHIPPING",

"curLevelRecommendFlag": true,

"shippingFee": "0.00",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "EMS_ZX_ZX_US",

"destination": "JP",

"deliveryLevel": "MODERATE",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_EMS_ZX_ZX_US_JP_1770882920614",

"discountRatio": 0.779279,

"shippingCost": "4.44",

"deliveryLevelDisplay": "标准 13-19天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-78%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费0.98=本线路运费成本4.44-本目的地第一条线路运费成本3.46",

"customTypeName": "",

"reachable": true,

"aplSort": 2,

"customType": "STANDARD",

"shippingFee": "0.98",

"reCalculateOverShippingCost": false

},

{

"shippingFeeAiFlag": true,

"deliveryOptionCode": "SF",

"destination": "JP",

"deliveryLevel": "FAST",

"price": "4.00",

"canReplaceDeliveryCodeList": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"CAINIAO_STANDARD"

],

"benchmarkCountryFlag": false,

"id": "12000056200201504_SF_JP_1770882920614",

"discountRatio": 0.905759,

"shippingCost": "3.82",

"deliveryLevelDisplay": "快速 8-14天",

"curLevelFirstDelivery": true,

"benchmarkFlag": false,

"discountRatioStr": "-91%",

"shippingFeeCalculateProcess": "当前目的地被您设为区域定价，由于本目的地第一条线路运费≤基准路线，因此外露运费0.36=本线路运费成本3.82-本目的地第一条线路运费成本3.46",

"customTypeName": "",

"reachable": true,

"aplSort": 8,

"customType": "STANDARD",

"shippingFee": "0.36",

"reCalculateOverShippingCost": false

}

],

"globalPrice": "5.00",

"length": "1.00",

"weight": "0.300",

"deliverySettingNeedRefresh": true,

"skuUniqueKeyForISV": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"logisticsAttribute": [

"274526"

],

"propertyDTOList": [

{

"vid": -1767005346178,

"vText": "cesi",

"pid": 5,

"pText": "Size"

},

{

"vid": -1767005642201,

"vText": "wode",

"pid": 327,

"pText": "Style"

},

{

"vid": -1767005608977,

"vText": "9ge",

"pid": 967,

"pText": "Quantity"

},

{

"vid": -1767005637504,

"vText": "niude",

"pid": 400032245,

"pText": "For vehicle model"

}

],

"skuFinalUniqueKey": "12000056200201504",

"width": "2.00",

"logisticsAttributeDisplay": "内电",

"canReplaceCountryDeliveryLevelDetailList": [],

"skuCargoPrice": "2.00",

"currencyCode": "USD",

"skuId": "12000056200201504",

"height": "4.00"

}

],

"semiChoiceCountries": [],

"itemId": 1005011670164551,

"freightId": "50164494212",

"sellerIntentionDTO": {

"globalBlackDeliveryOption": [

"AE_360LION_STANDARD"

],

"currentBlackShippingCountry": [],

"globalBlackShippingCountry": [

"OM",

"ALA",

"AL",

"GBA",

"DZ"

],

"globalPreferDeliveryOption": [

"CAINIAO_EXPEDITED_ECONOMY",

"CAINIAO_PREMIUM",

"CAINIAO_STANDARD_HEAVY",

"CAINIAO_STANDARD_SG",

"GES",

"CAINIAO_SUPER_ECONOMY_SG",

"YANWEN_ECONOMY",

"CAINIAO_ECONOMY_SG",

"EMS_ZX_ZX_US",

"YUNEXPRESS_PREMIUM",

"AE_OVERSIZED_STANDARD",

"CAINIAO_SUPER_ECONOMY",

"CPAP",

"FLYT_ECONOMY_SG",

"YANWEN_STANDARD_SG",

"LAOPOST",

"UBI",

"SUNYOU_RM",

"YANWEN_AM",

"SF_EPARCEL",

"ARAMEX",

"EMS",

"E_EMS",

"DHL",

"FEDEX_IE",

"AE_CN_SUPER_ECONOMY_G",

"YUNEXPRESS_STANDARD_SG",

"TOPYOU_ECONOMY_SG",

"CPAM",

"SUNYOU_ECONOMY_SG",

"FLYT",

"FOURPX_RM",

"UPS",

"UPSE",

"FEDEX",

"SF",

"CAINIAO_STANDARD"

],

"currentBaseShippingCountry": [],

"currentFreeShippingCountries": []

},

"isBlockEditByItem": true,

"deliveryOptionInfoList": [

{

"deliveryOptionName": "飞特物流",

"deliveryOption": "FLYT"

},

{

"deliveryOptionName": "顺丰国际挂号小包",

"deliveryOption": "SF_EPARCEL"

},

{

"deliveryOptionName": "中国邮政大包",

"deliveryOption": "CPAP"

},

{

"deliveryOptionName": "中国邮政挂号小包",

"deliveryOption": "CPAM"

},

{

"deliveryOptionName": "DHL",

"deliveryOption": "DHL"

},

{

"deliveryOptionName": "E特快",

"deliveryOption": "E_EMS"

},

{

"deliveryOptionName": "通邮特货经济",

"deliveryOption": "TOPYOU_ECONOMY_SG"

},

{

"deliveryOptionName": "UPS全球快捷",

"deliveryOption": "UPSE"

},

{

"deliveryOptionName": "超级经济Global",

"deliveryOption": "AE_CN_SUPER_ECONOMY_G"

},

{

"deliveryOptionName": "顺友特货经济",

"deliveryOption": "SUNYOU_ECONOMY_SG"

},

{

"deliveryOptionName": "递四方专线小包",

"deliveryOption": "FOURPX_RM"

},

{

"deliveryOptionName": "特货经济",

"deliveryOption": "CAINIAO_SUPER_ECONOMY_SG"

},

{

"deliveryOptionName": "燕文航空挂号小包",

"deliveryOption": "YANWEN_AM"

},

{

"deliveryOptionName": "菜鸟专线经济",

"deliveryOption": "CAINIAO_EXPEDITED_ECONOMY"

},

{

"deliveryOptionName": "顺丰速运",

"deliveryOption": "SF"

},

{

"deliveryOptionName": "超级经济-燕文",

"deliveryOption": "YANWEN_ECONOMY"

},

{

"deliveryOptionName": "UPS全球速快",

"deliveryOption": "UPS"

},

{

"deliveryOptionName": "通邮",

"deliveryOption": "LAOPOST"

},

{

"deliveryOptionName": "无忧物流-特货标准",

"deliveryOption": "CAINIAO_STANDARD_SG"

},

{

"deliveryOptionName": "无忧物流-优先",

"deliveryOption": "CAINIAO_PREMIUM"

},

{

"deliveryOptionName": "云途全球标快专线",

"deliveryOption": "YUNEXPRESS_PREMIUM"

},

{

"deliveryOptionName": "中东专线",

"deliveryOption": "ARAMEX"

},

{

"deliveryOptionName": "顺友",

"deliveryOption": "SUNYOU_RM"

},

{

"deliveryOptionName": "UBI",

"deliveryOption": "UBI"

},

{

"deliveryOptionName": "Fedex IP",

"deliveryOption": "FEDEX"

},

{

"deliveryOptionName": "无忧物流-特货特惠",

"deliveryOption": "CAINIAO_ECONOMY_SG"

},

{

"deliveryOptionName": "云途全球特货专线",

"deliveryOption": "YUNEXPRESS_STANDARD_SG"

},

{

"deliveryOptionName": "飞特特货经济",

"deliveryOption": "FLYT_ECONOMY_SG"

},

{

"deliveryOptionName": "EMS",

"deliveryOption": "EMS"

},

{

"deliveryOptionName": "无忧物流-海运大件专线",

"deliveryOption": "AE_OVERSIZED_STANDARD"

},

{

"deliveryOptionName": "无忧物流-陆运大件专线",

"deliveryOption": "CAINIAO_STANDARD_HEAVY"

},

{

"deliveryOptionName": "无忧物流-标准",

"deliveryOption": "CAINIAO_STANDARD"

},

{

"deliveryOptionName": "超级经济",

"deliveryOption": "CAINIAO_SUPER_ECONOMY"

},

{

"deliveryOptionName": "翼速专线",

"deliveryOption": "GES"

},

{

"deliveryOptionName": "e邮宝",

"deliveryOption": "EMS_ZX_ZX_US"

},

{

"deliveryOptionName": "Fedex IE",

"deliveryOption": "FEDEX_IE"

},

{

"deliveryOptionName": "燕文特货挂号",

"deliveryOption": "YANWEN_STANDARD_SG"

}

],

"deliveryVersionMap": {

"CAINIAO_STANDARD": "202601141768377593527",

"SF": "202602041770210495926",

"GES": "202512121765531072145",

"CAINIAO_PREMIUM": "202601121768197223879",

"EMS_ZX_ZX_US": "202601271769482362766",

"AE_CN_SUPER_ECONOMY_G": "202601131768297421919"

},

"aplNewFlag": "true"

},

"success": true,

"request_id": "21012d8417708829202113957",

"_trace_id_": "2106c50417708829199854317e1c6a"

}

}

###### 常见错误码

序号| 错误场景| errorCode（错误码）| error（错误信息）| 特别说明  
---|---|---|---|---  
1| ISV入参校验错误| null| 具体的参数错误原因|   
  
2| 系统内部错误|   
| System error|   
  
3.| 当前线路不可用且无法计算物流成本|   
| 当前线路不可用且无法计算物流成本，请重新替换其他线路|   
  
  
#### 3.3.2.3 AI运费模版采纳

  1. 接口路径：aliexpress.freight.redefining.createFreightTemplate
  2. 接口说明：



**采纳接口响应有以下几种类型**

  1. 1.类型一：正常链路回参告知创建的AI运费模板id及对应的skuUniqueKeyForISV，说明采纳成功可正常使用
  2. 2.类型二：回参包含needConfirmRateCardDeliveryList，代表当前采纳的结果中部分3PL线路需要商家确认价卡（此时不会真正创建AI运费模板），ISV链路中需要将该信息提示给商家，并由商家确认后，再次调用采纳接口，并将该信息作为入参传入；
  3. 此次采纳接口回参字段：needConfirmRateCardDeliveryList
  4. 下次采纳接口入参字段：confirmRateCardDeliveryList
  5. 3.类型三：采纳失败，根据错误码分析原因



##### 入参

scenarioBehaviorInfoDTO 

商品编辑/发布页的采纳：

巡检任务的采纳：

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
2| itemId| String| 是| 商品ID|   
  
3| freightId| String|   
| 商品维度运费模版ID|   
  
4| itemTagSet| String|   
| 商品维度数字标| 由Set<Long>格式对象转成JSONString传输  
5| taxType| String| （商品编辑/发布场景必传）| 税类型| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761222767-135331df-a6a2-4a03-b213-4f2d0000bcef.png)  
6| currency| String|   
| 币种|   
  
7| baseShippingCountries| String| 是| 基础运费国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
8| freeShippingCountries| String| 是| 包邮国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
9| itemBlackShippingCountries| String| 是| 黑名单国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
10| regionalPricingCountries| String| 是| 区域定价国家| 多个国家之间通过逗号分割，从推荐接口的返回里取  
11| scenarioBehaviorInfoDTO| String|   
| 场景行为信息数据传输对象，包含当前场景信息、商家操作类型以及操作详情等上下文信息| 具体对象结构见下面scenarioBehaviorInfoDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输。采纳的场景分两种：1.商品编辑/发布页的采纳2.巡检任务的采纳  
12| skuRequestList| String|   
| sku信息，CreateFreightSkuRequest对象的list。 List<CreateFreightSkuRequest>| 具体对象结构见下面CreateFreightSkuRequest的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输  
13| deliveryVersionMap| String|   
| 线路价卡版本| 从推荐接口出参获取由Map<String, String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
14| confirmRateCardDeliveryList| String|   
| 需要确认价卡的线路| 从创建接口的回参needConfirmRateCardDeliveryList获取。代表当前采纳的结果中部分3PL线路需要商家确认价卡，ISV链路中需要将该信息提示给商家，并由商家确认后，再次调用采纳接口。由List<String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
15| compressFlag| String| 是| 是否压缩，isv场景要求必须压缩| 写死传"true"  
16| compressedData| String| 是| 压缩后的数据 ，压缩的字段： 1.scenarioBehaviorInfoDTO（必传） 2.skuRequestList （必传）3.deliveryVersionMap（必传）4.confirmRateCardDeliveryList（非必传）| 压缩算法：URL编码->Gzip压缩->Base64压缩算法：URL编码->Gzip压缩->Base64  
  
###### scenarioBehaviorInfoDTO对象说明

序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| currentPageScenario| String| 是| 当前页面场景| 通过不同的传参，对应两种场景：1.发布，编辑场页下的模版采纳currentPageScenario必须填入PRODUCT_CREATE（商品创建场景）或者PRODUCT_EDIT（商品编辑场景）currentPopupSource必须填入PRODUCT_PAGE_AI_TEMPLATE_GENtriggerEventType必须填入ADOPT_FREIGHT_TEMPLATE2.巡检任务的采纳currentPageScenario必须填入PRODUCT_LISTcurrentPopupSource必须填入PRODUCT_LIST_INSPECTION_OPTIMIZEtriggerEventType必须填入ADOPT_FREIGHT_TEMPLATEinspectionTaskId必须不能为空  
2| currentPopupSource| String| 是| 当前弹窗来源  
3| triggerEventType| String| 是| 触发事件类型  
4| inspectionTaskId| String|   
| 当前巡检任务id  
  
###### CreateFreightSkuRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| freightId|   
| String| 是| sku运费模板id| 推荐接口获取  
2| propertyDTOList|   
| List<PropertyDTO>| 是| 销售属性list| 推荐接口获取  
3|   
| pid| Long| 是| 属性ID| PropertyDTO对象内的字段  
4|   
| vid| Long| 是| 属性值ID  
5|   
| pText| String|   
| 属性名  
6|   
| vText| String|   
| 属性值  
7|   
| alias| String|   
| 属性值别名  
8| logisticsAttribute|   
| List<String>| 是| 物流属性列表，描述SKU的物流特性| 推荐接口获取  
9| length|   
| String| 是| 长度，单位：厘米(cm)| 推荐接口获取  
10| width|   
| String| 是| 宽度，单位：厘米(cm)| 推荐接口获取  
11| height|   
| String| 是| 高度，单位：厘米(cm)| 推荐接口获取  
12| weight|   
| String| 是| 重量，单位：千克(kg)| 推荐接口获取  
13| skuTags|   
| Set<Long>| 否| 商品维度数字标|   
  
14| detailRequestList|   
| List<UpdateFreightTemplateDetailRequest>| 是| 模版详情| 推荐接口获取  
15|   
| id| String| 是| 明细唯一标识| UpdateFreightTemplateDetailRequest对象内的字段。都可以通过推荐接口的返回获取。  
16|   
| deliveryOptionCode| String| 是| 线路code  
17|   
| destination| String| 是| 目的地二字码  
18|   
| shippingCost| BigDecimal| 是| 运费成本，即标准运费结果  
19|   
| shippingFee| BigDecimal| 是| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税  
20|   
| price| BigDecimal| 是| 零售价  
21|   
| benchmarkFlag| Boolean| 是| 是否是基准值  
22|   
| reachable| Boolean| 是| 是否可达  
23|   
| priceReductionReachableFlag| Boolean| 是| 降价可达标识  
24|   
| deliveryLevel| String| 是| 线路等级   
  
###### 根据推荐接口的入参获得推荐出口出参从而build采纳入参的伪代码

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public DadaResponse<CreateFreightTemplateRequest> buildCreateRequestByRecommendRequest(RecommendFreightTemplateRequest request,List<OptionVO> needConfirmRateCardDeliveryList) {

DadaResponse<RecommendFreightTemplateResponse> recommendFreightTemplateResponseDadaResponse = logisticsAgentFreightTemplateFacade.recommendFreightTemplate(request);

RecommendFreightTemplateResponse data = recommendFreightTemplateResponseDadaResponse.getData();

//把recommendFreightTemplateResponse里的数据填充到createFreightTemplateRequest

CreateFreightTemplateRequest createFreightTemplateRequest = new CreateFreightTemplateRequest();

SellerIntentionDTO sellerIntentionDTO = data.getSellerIntentionDTO();

if(sellerIntentionDTO==null){

sellerIntentionDTO=JSON.parseObject(request.getSellerIntentionDTO(),SellerIntentionDTO.class);

}

List<SkuResponse> skuResponseList = data.getSkuResponseList();

List<Long> skuIdList = skuResponseList.stream().map(SkuResponse::getSkuId).map(Long::valueOf).collect(Collectors.toList());

//查询ic获取商品标和sku标等信息

IcDataResponse icData = iCUtilsFacade.queryFreightItem(data.getItemId(), skuIdList).getModule();

//压缩数据

String CompressedData = getCompressedData(request, needConfirmRateCardDeliveryList, data);

  


createFreightTemplateRequest.setItemId(data.getItemId().toString());

createFreightTemplateRequest.setFreightId(data.getFreightId());

createFreightTemplateRequest.setItemTagSet(JSON.toJSONString(icData.getItemTags()));

createFreightTemplateRequest.setTaxType(icData.getTaxType());

createFreightTemplateRequest.setCurrency(icData.getCurrencyCode());

createFreightTemplateRequest.setBaseShippingCountries(CommonConvertUtils.listToString(sellerIntentionDTO.getCurrentBaseShippingCountry(),","));

createFreightTemplateRequest.setFreeShippingCountries(CommonConvertUtils.listToString(sellerIntentionDTO.getCurrentFreeShippingCountries(),","));

createFreightTemplateRequest.setItemBlackShippingCountries(CommonConvertUtils.listToString(sellerIntentionDTO.getCurrentBlackShippingCountry(),","));

createFreightTemplateRequest.setRegionalPricingCountries(CommonConvertUtils.listToString(data.getRegionalPricingCountries(),","));

createFreightTemplateRequest.setDeliveryVersionMap(JSON.toJSONString(data.getDeliveryVersionMap()));

createFreightTemplateRequest.setCompressFlag("true");

createFreightTemplateRequest.setCompressedData(CompressedData);

createFreightTemplateRequest.setSellerId(request.getSellerId());

  


  


DadaResponse<CreateFreightTemplateRequest> response = new DadaResponse<>();

response.setSuccess(true);

response.setData(createFreightTemplateRequest);

return response;

}

###### 压缩解压缩代码参考

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

@Slf4j

public class CompressUtil {

  


/**

* 使用Gzip压缩字符串，然后用Base64编码

* 先进行 URL 编码

*

* @param data 要压缩的数据

* @return 压缩后的Base64编码字符串

*/

public static String compressAndEncode(String data) {

try {

// 先进行 URL 编码

String encodedData = URLEncoder.encode(data, StandardCharsets.UTF_8.toString());

  


ByteArrayOutputStream baos = new ByteArrayOutputStream();

GZIPOutputStream gzos = new GZIPOutputStream(baos);

gzos.write(encodedData.getBytes(StandardCharsets.UTF_8));

gzos.close();

byte[] compressedBytes = baos.toByteArray();

baos.close();

return Base64.getEncoder().encodeToString(compressedBytes);

} catch (Exception e) {

log.error("Failed to compress data with gzip", e);

return null;

}

}

  


/**

* 先进行Base64解码，再进行GZIP解压，最后进行URL解码

*

* @param compressedData 压缩后的Base64编码字符串

* @return 解压并解码后的原始数据

*/

public static String decompressAndDecode(String compressedData) {

try {

// 先进行Base64解码

byte[] decodedBytes = Base64.getDecoder().decode(compressedData);

  


// 再进行GZIP解压

ByteArrayInputStream bais = new ByteArrayInputStream(decodedBytes);

GZIPInputStream gzis = new GZIPInputStream(bais);

ByteArrayOutputStream baos = new ByteArrayOutputStream();

  


byte[] buffer = new byte[1024];

int len;

while ((len = gzis.read(buffer)) > 0) {

baos.write(buffer, 0, len);

}

  


gzis.close();

bais.close();

baos.close();

  


// 获取解压后的数据

String decompressedData = baos.toString(StandardCharsets.UTF_8.name());

  


// 先进行 URL 解码

String decodedData = URLDecoder.decode(decompressedData, StandardCharsets.UTF_8.toString());

  


return decodedData;

} catch (Exception e) {

log.error("Failed to decompress data from gzip", e);

return null;

}

}

}

###### 入参范例

 _商品创建场景下AI运费模版采纳的入参_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"regionalPricingCountries": "UK,US",

"compressedData": "H4sIAAAAAAAAAN2XXW+bMBSGf02uJiEDMYZLykeLmgRESNtdIZq4YJUBM5Au+/UzKSXEaVjWRtG2G4Tkc14fP6+NDyN0NZKkcomziJL8CifRmuTUyZ5yM3DZyEjWmyeLggZ7WdaU4qzyohjP25zXgSZu++L5rrkwgtDwLT2w2kHJ2E/Pi7qY5zVd4iPZnn5thboTBtbUmzCd8NqacVoVJXGMqbVmgsGm4JV00/WC0PYt5/om6HTaIGS2Smzpz7WPv9e4rCakrHYrhlfdole4ikjaj9pNtYt6xNky+RbRZzuN4i6iojXuSl7hlKwx3UzwGqdcvVPXtPxDYm8pblGRPDPyFb9OQ3dmju6G80CfmbpvHuSXFcmiJplLXNxyoWTFRYgAQCCKioY0KAJ1HPJzhYvbUEQIqEgDmixDjVMsKOk5rAgAdEMUR8skekzx+6TKhBQFyWIj79GGUFDUgxAb7zRAM0VjrvEbW56itDzNl/nEvf+sJ+GNpd99vagz2xkv7Y8qQHHQH0lQ5TP7Y+vz4KP+eL41dRbTSxjTTnVhRxADPnxiRCRI5z4yl7TEMT5tiWMMWvIR7qKoCmNlELwiCUj9C8AvvPnhnXOM9sz+Y9qNfjizz48YMoBoELGGBKD9a4g9/rY5EbF3/78gvngn9MB/bj5w3z5Mz45flkVhDAbxSwgKaNvOQrMLTDCJk4pbwfYq2a8pxVlcJSfE5THrecmy1CvWcz/WVR9867kEJAZGbgd6xRQ0LzCtNuxv4mjnXAT4B1/vnPzEX0T+duwZswOzPjV93UtXIQBAE1WOHfsbsNkmSRcZYd3+Ld5wuiDsEve1X45B52m+kNUQ9Lac9ufkbc/fYVqyfTuNitHBL9mRbf+mzZxR2NYdi0hRZYSgJkMJcTW9f/lyClKjIGpIkmS2yzmF3iduL00C4+ZYsAM01qCm8DAGG+X9+RshBUGAQHMCtR2u7fMXnunaTccOAAA=",

"freeShippingCountries": "UK,US",

"compressFlag": "true",

"itemId": "1005011697951083",

"baseShippingCountries": "UK",

"sellerId": 200042360,

"currency": "USD",

"itemBlackShippingCountries": "AR,BO,BR,BQ,CL,VE,UY,SR,PE,PY,AN,GF,GY,FK,CC,CO,EC,AF,AM,AZ,BH,BD,BT,IO,BN,KH,CN,JO,JP,IL,IR,IQ,ID,IN,GE,HK,TLS,YE,VN,UZ,AE,TM,TH,TR,TJ,TW,SY,LK,QA,SA,SG,PK,PS,PH,MV,MN,MM,NP,KP,OM,MY,KZ,KR,KW,KG,LA,LB,MO,ALA,AL,GBA,AD,AT,BY,BE,BA,BG,HR,CY,CZ,DK,EE,FO,IS,HU,GGY,GR,GI,FI,FR,FX,DE,IE,IM,IT,JEY,KS,LV,LT,LI,CH,SE,VA,UA,YU,SJ,ES,SI,SK,SCT,SRB,SX,SM,RU,NO,PL,PT,MD,RO,MT,MC,MNE,NL,MK,LU,ZW,SC,SL,BV,AQ,US,VI,TC,CW,TT,VC,PA,PR,BLM,KN,LC,MAF,PM,NI,MS,UM,MX,DZ,AO,ASC,BJ,BW,BF,BI,CM,CV,CF,TD,EAZ,ZM,EH,UG,TN,SD,SZ,TZ,CG,BZ,MQ,JM,DM,DO,SV,AU,FJ,CX,CK,NU,NZ,NC,NR,TO,TV,KM,ZR,CI,DJ,EG,GQ,ER,MZ,MA,MU,MR,ML,MW,LY,MG,LR,GW,KE,LS,ET,GA,GM,GH,GN,TG,SO,ZA,SS,SN,ST,SH,RW,NA,NE,NG,RE,AS,AI,AG,AW,BS,BB,BM,VG,CA,CU,CR,KY,HT,HN,GT,GD,GP,GL,PF,YT,MH,WS,SB,PG,PN,VU,MP,GU,KI,FM,TF,TK,HM,WF",

"taxType": "3pl"

}

解压的数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"baseShippingCountries": "UK",

"compressFlag": "false",

"currency": "USD",

"deliveryVersionMap": "{\"CAINIAO_STANDARD\":\"202601141768377593527\",\"CAINIAO_PREMIUM\":\"202601121768197223879\",\"UPSE\":\"202602041770210495960\",\"CAINIAO_STANDARD_HEAVY\":\"202601041767507051089\"}",

"freeShippingCountries": "UK,US",

"isvFlag": "true",

"itemBlackShippingCountries": "AR,BO,BR,BQ,CL,VE,UY,SR,PE,PY,AN,GF,GY,FK,CC,CO,EC,AF,AM,AZ,BH,BD,BT,IO,BN,KH,CN,JO,JP,IL,IR,IQ,ID,IN,GE,HK,TLS,YE,VN,UZ,AE,TM,TH,TR,TJ,TW,SY,LK,QA,SA,SG,PK,PS,PH,MV,MN,MM,NP,KP,OM,MY,KZ,KR,KW,KG,LA,LB,MO,ALA,AL,GBA,AD,AT,BY,BE,BA,BG,HR,CY,CZ,DK,EE,FO,IS,HU,GGY,GR,GI,FI,FR,FX,DE,IE,IM,IT,JEY,KS,LV,LT,LI,CH,SE,VA,UA,YU,SJ,ES,SI,SK,SCT,SRB,SX,SM,RU,NO,PL,PT,MD,RO,MT,MC,MNE,NL,MK,LU,ZW,SC,SL,BV,AQ,US,VI,TC,CW,TT,VC,PA,PR,BLM,KN,LC,MAF,PM,NI,MS,UM,MX,DZ,AO,ASC,BJ,BW,BF,BI,CM,CV,CF,TD,EAZ,ZM,EH,UG,TN,SD,SZ,TZ,CG,BZ,MQ,JM,DM,DO,SV,AU,FJ,CX,CK,NU,NZ,NC,NR,TO,TV,KM,ZR,CI,DJ,EG,GQ,ER,MZ,MA,MU,MR,ML,MW,LY,MG,LR,GW,KE,LS,ET,GA,GM,GH,GN,TG,SO,ZA,SS,SN,ST,SH,RW,NA,NE,NG,RE,AS,AI,AG,AW,BS,BB,BM,VG,CA,CU,CR,KY,HT,HN,GT,GD,GP,GL,PF,YT,MH,WS,SB,PG,PN,VU,MP,GU,KI,FM,TF,TK,HM,WF",

"itemId": "1005011697951083",

"regionalPricingCountries": "UK,US",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_CREATE\",\"currentPopupSource\":\"PRODUCT_PAGE_AI_TEMPLATE_GEN\",\"triggerEventType\":\"ADOPT_FREIGHT_TEMPLATE\"}",

"sellerId": 200042360,

"skuRequestList": "[{\"detailRequestList\":[{\"benchmarkFlag\":true,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"UK\",\"id\":\"1005011697951084_CAINIAO_STANDARD_UK_1770879093359\",\"price\":6.00,\"reachable\":true,\"shippingCost\":55.68,\"shippingFee\":0.00},{\"benchmarkFlag\":false,\"deliveryLevel\":\"SLOW\",\"deliveryOptionCode\":\"CAINIAO_STANDARD_HEAVY\",\"destination\":\"UK\",\"id\":\"1005011697951084_CAINIAO_STANDARD_HEAVY_UK_1770879093359\",\"price\":6.00,\"reachable\":true,\"shippingCost\":58.51,\"shippingFee\":2.83},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"UK\",\"id\":\"1005011697951084_CAINIAO_PREMIUM_UK_1770879093359\",\"price\":6.00,\"reachable\":true,\"shippingCost\":72.88,\"shippingFee\":17.20},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"IC\",\"id\":\"1005011697951084_CAINIAO_PREMIUM_IC_1770879093359\",\"reachable\":true,\"shippingCost\":118.46,\"shippingFee\":62.78},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"UPSE\",\"destination\":\"NF\",\"id\":\"1005011697951084_UPSE_NF_1770879093359\",\"reachable\":true,\"shippingCost\":152.77,\"shippingFee\":97.09},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"UPSE\",\"destination\":\"PW\",\"id\":\"1005011697951084_UPSE_PW_1770879093359\",\"reachable\":true,\"shippingCost\":152.77,\"shippingFee\":97.09},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"XM\",\"id\":\"1005011697951084_CAINIAO_STANDARD_XM_1770879093359\",\"reachable\":true,\"shippingCost\":331.40,\"shippingFee\":275.72}],\"height\":\"6.00\",\"length\":\"6.00\",\"logisticsAttribute\":[\"2025103\"],\"propertyDTOList\":[{\"pText\":\"Size 1\",\"pid\":0,\"vText\":\"Size 1\",\"vid\":85000918}],\"skuFinalUniqueKey\":\"0_85000918\",\"weight\":\"6.000\",\"width\":\"6.00\"}]",

"taxType": "3pl"

}

]

_商品编辑场景下AI运费模版采纳的入参_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"regionalPricingCountries": "DE,NO,RU,PT,JP,LT,FR,UA,NZ,HU,SA,BR,SG,MA,UK,ID,US,CA,IL,CH,KR,CL,MX,IT,MY,CO,ES,AU,PL,NL,TR",

"compressedData": "H4sIAAAAAAAAANVY23LaSBD9Gj+lVjUXze1RBuFQNoYFsfGbSoYJqKxIii542a/PSCgjGGOF8oIT+wF3afpy+nRPj0ZX7PoKoXwh4yALk2u5DjZhkg3jr0nfG6uVK+xUv0qL9JSwKLNMxsUkWMlZY7NbqPRqYTId9+c9z3f7Q69ZQr1D4yQt01lSZgv5iu3EuXF9Z+h77mhy53iuf+PeG76KLFytZOZulENvm5qenP544vmDqTu8+expP40S6zeeVOJP5VR+L2Ve3IV50eZLrnXKS1kEYbSv1YZqtR5lvFh/C7KnQRSstEaRlVJDXsoo3Mhseyc3MjLwjsZ9d9oiNE3GaREmcS9Zmnn2nOH90Bn7M8+57zvT/gv7vAjjoDI2DOe3hmq4NDQgAuqPUPUPAUiA7ZvB/PmtDxkDnENCOADQcJlm4V6JbQsAvZTJYLEOHiN5nKp8HaZpGK96yR7dxBLghcZAti5AFaEqbu8XZfkaRPlpdRk4M7OLT67JZOqOhvPRu5SkifXOFcHQAqKzJIhYUHzgmgx7/78mw15nTd5EvG1x1E08twQ6M/HvPqTuB2cYUveDs9MPkUXtTvqpxew/oO3nk9lFyVb+L8EvBRbtHvXEtti5Z/27t/fkyxnae/Ll/O2txjrvpt+C/A9o74Hbdx8uSncd4RIc29xisJNjG1kcfvQWn92YA+gtPa68XKLJBfnFDAfko/P/YL7qvIX+h9FvPEFJX6utZbhaFwb++iX2EFAk41WxNvM8opes1HUuXOROoa6Tj2WxT3tTccRsgmjzfA9LmiWpzIqtuiW/eidMPfmvCXcW/icNGOleTdqO3BwxXsg8NIw3e8Z/QUaZqiW2KWTmfD4KpthGXWgwYp14nttO7cJDbaRa6wQ8f5dBXITFtgOSoN2QxOokRIALxk5ANEiyTxu5DheR/PRNZRt1QLPVPsKqIbtrGIflaaRhpjajsQPyp3KgNno0j8PvpbyVW8M58Q97wFcV9A/L4CsG/UMefI3cN6IfwlTRvWCV7/c6AiqoXd0BkRCUVG8N1OYcV0+4DWFlDAVTK9Vhp7Q5EFqqrzA7CWsJaEnrMV5LgGIo9LNWolpiWrLruJTyNhojWqpiYCwgJjs1iFsAdBcMCU41FKqDUR2M6mC08qKGBK0XIccMwJ0TrGht3GGK0U5N2HV4DgWoUKpK8SZB9QTu/NezuMYmOKgr0Myh6hERFCG9WKsBwTlruCYKex0AgboeSo0RUuUHCWSi3tJ1zrUpYhjWGCGENvuZO1U57bXd87HBCyz8YqI+h8sXgxe1g7dp5ubb289T7x+Z5erkGgVpY4ba742vHHzaN0AUKOCqaxXtjAhMVH6HmPZfEg/sELCrYw1BYCtOgTDsjn8yMCKjKrIiHSHMmemhvX11xLVxS079+wMe0kv3khUAAA==",

"freeShippingCountries": "UK,US",

"itemTagSet": "[526666,1837018,2022549,299658,648839,84112,526940,381904,534878,2019016,2000201,1998022,1959622,1976581,1998021,2028091,1098872,1975029,2028082,2028083,2028080,382058,1997553,2028081,1517927,2028078,2006319,2028079,2028076,2028077,1961321,2028074,1966891,2028075,273138,111478,2028070,339135,1961383,2028068,2028069,2028066,2028067,2028065]",

"compressFlag": "true",

"itemId": "1005011670164551",

"baseShippingCountries": "UK",

"sellerId": 200042360,

"freightId": "50164494212",

"currency": "USD",

"itemBlackShippingCountries": "AR,BO,BR,BQ,CL,VE,UY,SR,PE,PY,AN,GF,GY,FK,CC,CO,EC,AF,AM,AZ,BH,BD,BT,IO,BN,KH,CN,JO,JP,IL,IR,IQ,ID,IN,GE,HK,TLS,YE,VN,UZ,AE,TM,TH,TR,TJ,TW,SY,LK,QA,SA,SG,PK,PS,PH,MV,MN,MM,NP,KP,OM,MY,KZ,KR,KW,KG,LA,LB,MO,ALA,AL,GBA,AD,AT,BY,BE,BA,BG,HR,CY,CZ,DK,EE,FO,IS,HU,GGY,GR,GI,FI,FR,FX,DE,IE,IM,IT,JEY,KS,LV,LT,LI,CH,SE,VA,UA,YU,SJ,ES,SI,SK,SCT,SRB,SX,SM,RU,NO,PL,PT,MD,RO,MT,MC,MNE,NL,MK,LU,ZW,SC,SL,BV,AQ,US,VI,TC,CW,TT,VC,PA,PR,BLM,KN,LC,MAF,PM,NI,MS,UM,MX,DZ,AO,ASC,BJ,BW,BF,BI,CM,CV,CF,TD,EAZ,ZM,EH,UG,TN,SD,SZ,TZ,CG,BZ,MQ,JM,DM,DO,SV,AU,FJ,CX,CK,NU,NZ,NC,NR,TO,TV,KM,ZR,CI,DJ,EG,GQ,ER,MZ,MA,MU,MR,ML,MW,LY,MG,LR,GW,KE,LS,ET,GA,GM,GH,GN,TG,SO,ZA,SS,SN,ST,SH,RW,NA,NE,NG,RE,AS,AI,AG,AW,BS,BB,BM,VG,CA,CU,CR,KY,HT,HN,GT,GD,GP,GL,PF,YT,MH,WS,SB,PG,PN,VU,MP,GU,KI,FM,TF,TK,HM,WF",

"taxType": "3pl"

}

解压的数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"baseShippingCountries": "UK",

"compressFlag": "false",

"currency": "USD",

"deliveryVersionMap": "{\"CAINIAO_STANDARD\":\"202601141768377593527\",\"FEDEX\":\"202602041770210495909\",\"CAINIAO_PREMIUM\":\"202601121768197223879\",\"UPS\":\"202602041770210495943\"}",

"freeShippingCountries": "UK,US",

"freightId": "50164494212",

"isvFlag": "true",

"itemBlackShippingCountries": "AR,BO,BR,BQ,CL,VE,UY,SR,PE,PY,AN,GF,GY,FK,CC,CO,EC,AF,AM,AZ,BH,BD,BT,IO,BN,KH,CN,JO,JP,IL,IR,IQ,ID,IN,GE,HK,TLS,YE,VN,UZ,AE,TM,TH,TR,TJ,TW,SY,LK,QA,SA,SG,PK,PS,PH,MV,MN,MM,NP,KP,OM,MY,KZ,KR,KW,KG,LA,LB,MO,ALA,AL,GBA,AD,AT,BY,BE,BA,BG,HR,CY,CZ,DK,EE,FO,IS,HU,GGY,GR,GI,FI,FR,FX,DE,IE,IM,IT,JEY,KS,LV,LT,LI,CH,SE,VA,UA,YU,SJ,ES,SI,SK,SCT,SRB,SX,SM,RU,NO,PL,PT,MD,RO,MT,MC,MNE,NL,MK,LU,ZW,SC,SL,BV,AQ,US,VI,TC,CW,TT,VC,PA,PR,BLM,KN,LC,MAF,PM,NI,MS,UM,MX,DZ,AO,ASC,BJ,BW,BF,BI,CM,CV,CF,TD,EAZ,ZM,EH,UG,TN,SD,SZ,TZ,CG,BZ,MQ,JM,DM,DO,SV,AU,FJ,CX,CK,NU,NZ,NC,NR,TO,TV,KM,ZR,CI,DJ,EG,GQ,ER,MZ,MA,MU,MR,ML,MW,LY,MG,LR,GW,KE,LS,ET,GA,GM,GH,GN,TG,SO,ZA,SS,SN,ST,SH,RW,NA,NE,NG,RE,AS,AI,AG,AW,BS,BB,BM,VG,CA,CU,CR,KY,HT,HN,GT,GD,GP,GL,PF,YT,MH,WS,SB,PG,PN,VU,MP,GU,KI,FM,TF,TK,HM,WF",

"itemId": "1005011670164551",

"itemTagSet": "[526666,1837018,2022549,299658,648839,84112,526940,381904,534878,2019016,2000201,1998022,1959622,1976581,1998021,2028091,1098872,1975029,2028082,2028083,2028080,382058,1997553,2028081,1517927,2028078,2006319,2028079,2028076,2028077,1961321,2028074,1966891,2028075,273138,111478,2028070,339135,1961383,2028068,2028069,2028066,2028067,2028065]",

"regionalPricingCountries": "DE,NO,RU,PT,JP,LT,FR,UA,NZ,HU,SA,BR,SG,MA,UK,ID,US,CA,IL,CH,KR,CL,MX,IT,MY,CO,ES,AU,PL,NL,TR",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_EDIT\",\"currentPopupSource\":\"PRODUCT_PAGE_AI_TEMPLATE_GEN\",\"triggerEventType\":\"ADOPT_FREIGHT_TEMPLATE\"}",

"sellerId": 200042360,

"skuRequestList": "[{\"detailRequestList\":[{\"benchmarkFlag\":true,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"UK\",\"id\":\"12000056200201504_CAINIAO_STANDARD_UK_1770881558001\",\"price\":4.00,\"reachable\":true,\"shippingCost\":5.90,\"shippingFee\":0.00},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"UK\",\"id\":\"12000056200201504_CAINIAO_PREMIUM_UK_1770881558001\",\"price\":4.00,\"reachable\":true,\"shippingCost\":31.09,\"shippingFee\":25.19},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"IC\",\"id\":\"12000056200201504_CAINIAO_PREMIUM_IC_1770881558001\",\"reachable\":true,\"shippingCost\":34.82,\"shippingFee\":28.92},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"NF\",\"id\":\"12000056200201504_CAINIAO_STANDARD_NF_1770881558001\",\"reachable\":true,\"shippingCost\":12.64,\"shippingFee\":6.74},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"UPS\",\"destination\":\"NF\",\"id\":\"12000056200201504_UPS_NF_1770881558001\",\"reachable\":true,\"shippingCost\":60.60,\"shippingFee\":54.70},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"PW\",\"id\":\"12000056200201504_CAINIAO_STANDARD_PW_1770881558001\",\"reachable\":true,\"shippingCost\":11.08,\"shippingFee\":5.18},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"FEDEX\",\"destination\":\"PW\",\"id\":\"12000056200201504_FEDEX_PW_1770881558001\",\"reachable\":true,\"shippingCost\":48.71,\"shippingFee\":42.81},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"SGS\",\"id\":\"12000056200201504_CAINIAO_STANDARD_SGS_1770881558001\",\"reachable\":true,\"shippingCost\":11.95,\"shippingFee\":6.05},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"XM\",\"id\":\"12000056200201504_CAINIAO_STANDARD_XM_1770881558001\",\"reachable\":true,\"shippingCost\":12.64,\"shippingFee\":6.74}],\"height\":\"4.00\",\"length\":\"1.00\",\"logisticsAttribute\":[\"274526\"],\"propertyDTOList\":[{\"pText\":\"Size\",\"pid\":5,\"vText\":\"cesi\",\"vid\":-1767005346178},{\"pText\":\"Style\",\"pid\":327,\"vText\":\"wode\",\"vid\":-1767005642201},{\"pText\":\"Quantity\",\"pid\":967,\"vText\":\"9ge\",\"vid\":-1767005608977},{\"pText\":\"For vehicle model\",\"pid\":400032245,\"vText\":\"niude\",\"vid\":-1767005637504}],\"skuFinalUniqueKey\":\"5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504\",\"skuTags\":[2022549,299658,648839,84112,1976581,2028091,2028082,2028083,2028080,2028081,2028078,2006319,2028079,2028076,2028077,2028074,1966891,2028075,2028070,339135,1961383,2028068,2029860,2028069,2028066,2028067,2028065,526666,1837018,2030038,2023632,526940,381904,534878,2019016,2000201,1998022,274526,1959622,1998021,1098872,1975029,382058,1997553,1517927,1961321,273138,111478,2029665],\"weight\":\"0.300\",\"width\":\"2.00\"}]",

"taxType": "3pl"

}

]

_商品巡检场景下AI运费模版采纳的入参_

压缩后数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"regionalPricingCountries": "DE,NO,RU,PT,JP,LT,FR,NZ,UA,HU,SA,BR,MA,SG,UK,ID,US,CA,IL,CH,KR,CL,MX,IT,CO,MY,ES,AU,PL,NL,TR",

"compressedData": "H4sIAAAAAAAAANVY23LaSBD9Gj+lVjX30TxiIWxic1kk7yUvKhlPQGUitEKQsF+/LSFGMBCF7HqpsssFXaO+nOnTPT3iRt7eELKa6jTOk+WtnsebZJn308/LbjiCJze0U36CFvdAmK7zXKfFOJ7poLbZPSj1KmE8GXWfvDB67Adh/Yh4x8bLbJ0Fy3U+1S22UX8YjH0v7I+G0Wgc9gf9T77lL0lXmZ4WyTIN49Vr/8XyxhVFCFs2RZ7MZjr3NwAk3GY2gk4XYkW9id+/uw+j0B+MHzvhPq7s1p4gYa/rif5rrVfFY7IqmjzxW5OqF13EyeJQqwnVaD3rdDr/EuevvUU8MxpFvtYG8oteJBudbx/1Ri8svINR1580CG2TUVZmx1u+2Pv0Ov1hvzOKgrAz7HYm3RP7VZGkcWlsGT5MbBLstGOC4I8L+CIIc8QiO1j0MImwlMhVWAjscma5zPLkoDSYWc91PJ3Hzwt9Pk+reZJlSTrzlge5po5LTjR6unGBHIQqZr0fcPI5XqwuI6XXOSn9iwkZT/xB/2lwFT7qWNekAwuHiFY+MHEYe2NCrt4l3v0bdIl3fzValMN5KyvckfS9k9I9mR//gpSufzVShOO6raRQB4l3fHT9Fz72R9cV6aDYIaqVDyIdJt97l/jBG3SJH1yxS34wUP6HeRI8jn73f75ROn7kDaPgaexPIt8bDUeDP6O7i4n5OP55Ys5GjD6Or3j9Yu3s7K9fvGvU5jqZzQtrb8xBFsyFTmfF3E7BqdpyBnfvZLrqFHD3f14Xh6zU9UAk41BFu/UDJFm+zHRebOFV6LsX+CzU32ywQfK3tpN6wFYzajdnjKd6lVjGmwPjX7AUElimTGDpWoV9FkyxXbShoUS24vnaFHIbHsEIFN0FeH5dx2mRFNsWSEq0Q1KzixBBhUv7PD6HqLfMP2z0PJku9IcvsNtFCzQGHUahHNs5TJP1ZUmjEtrUqn94t+zBEbB4ShN4d3zQW8s5j45rIAIGo2MaIshgdJyHyCCPrOjHMCF6GM9Wh7VOEARl5ewjSgleXkoEc11arrgM49IYKwlPcKmDiIuUkarXr51EjYSMZPSkW0lIUKzMWiMJI0kjsSquEG4TTXIjlTEoVZjynRqmDQCxC0aUKwwUYYIJE0yYYKJ2TDAug8FxISo17FKJ8M4dhQTXjqmgZKemWB2BIFVBcrFCJXJgz603DStY7LXcOhHlGW7WVLUH5aKKqfq8Kpe4EoSYh6UBRsp1Zc0JR9WdhboEVbyBmuS8zAPmWCoi97siwkjNGttnjmCzRoxUZVNSXO0Z0sLq3ZTPjD42a3taQTIRMDNSk18TAdd8AcX8sEG+nhsQyKFWJX9NXk7mAzHzoe65+vec/ez+TecrGL2DOKutSPPb13euVMY1IgLBjqC5oCYkV5RDKo8hBb1zRgSxch4TjBjwaQbR3ujOXMkOrDgusww9xylGkmA4kI6tzt/KLbClB6hHSQh1odmOPfiDIPr0R/n/dAYAmBMJ5oq5UO1ECht2223HgkFLGERJRrDCqiGo+vwH2Oqp1KIUAAA=",

"itemTagSet": "[526666,1837018,2022549,299658,648839,84112,526940,381904,534878,2019016,2000201,1998022,1959622,1976581,1998021,2028091,1098872,1975029,2028082,2028083,2028080,382058,1997553,2028081,1517927,2028078,2006319,2028079,2028076,2028077,1961321,2028074,1966891,2028075,273138,111478,2028070,339135,1961383,2028068,2028069,2028066,2028067,2028065]",

"compressFlag": "true",

"itemId": "1005011670164551",

"sellerId": 200042360,

"freightId": "50164494212",

"currency": "USD",

"taxType": "3pl"

}

解压的数据

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressFlag": "false",

"currency": "USD",

"deliveryVersionMap": "{\"CAINIAO_STANDARD\":\"202601141768377593527\",\"SF\":\"202602041770210495926\",\"GES\":\"202512121765531072145\",\"CAINIAO_PREMIUM\":\"202601121768197223879\",\"EMS_ZX_ZX_US\":\"202601271769482362766\",\"AE_CN_SUPER_ECONOMY_G\":\"202601131768297421919\"}",

"freightId": "50164494212",

"isvFlag": "true",

"itemId": "1005011670164551",

"itemTagSet": "[2022549,299658,648839,84112,1976581,2028091,2028082,2028083,2028080,2028081,2028078,2006319,2028079,2028076,2028077,2028074,1966891,2028075,2028070,339135,1961383,2028068,2028069,2028066,2028067,2028065,2022111,526666,1837018,526940,2022090,381904,534878,2019016,2022088,2000201,2022089,1998022,1959622,1998021,1098872,1975029,382058,1997553,1517927,2022126,2022127,2022124,1961321,2022122,2022123,273138,111478,2022121,2022118,2022119,2022117,2022114,2022115,2022112,2022113]",

"regionalPricingCountries": "DE,NO,RU,PT,JP,LT,FR,NZ,UA,HU,SA,BR,MA,SG,UK,ID,US,CA,IL,CH,KR,CL,MX,IT,CO,MY,ES,AU,PL,NL,TR",

"scenarioBehaviorInfoDTO": "{\"currentPageScenario\":\"PRODUCT_LIST\",\"currentPopupSource\":\"PRODUCT_LIST_INSPECTION_OPTIMIZE\",\"inspectionTaskId\":\"593001\",\"triggerEventType\":\"ADOPT_FREIGHT_TEMPLATE\"}",

"sellerId": 200042360,

"skuRequestList": "[{\"detailRequestList\":[{\"benchmarkFlag\":true,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"KR\",\"id\":\"12000056200201504_CAINIAO_STANDARD_KR_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":3.82,\"shippingFee\":0.00},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"KR\",\"id\":\"12000056200201504_CAINIAO_PREMIUM_KR_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":16.26,\"shippingFee\":12.44},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"CH\",\"id\":\"12000056200201504_CAINIAO_STANDARD_CH_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":9.55,\"shippingFee\":5.73},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"DE\",\"id\":\"12000056200201504_CAINIAO_STANDARD_DE_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":6.88,\"shippingFee\":3.06},{\"benchmarkFlag\":false,\"deliveryLevel\":\"FAST\",\"deliveryOptionCode\":\"CAINIAO_PREMIUM\",\"destination\":\"DE\",\"id\":\"12000056200201504_CAINIAO_PREMIUM_DE_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":31.29,\"shippingFee\":27.47},{\"benchmarkFlag\":false,\"deliveryLevel\":\"MODERATE\",\"deliveryOptionCode\":\"CAINIAO_STANDARD\",\"destination\":\"ES\",\"id\":\"12000056200201504_CAINIAO_STANDARD_ES_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":6.26,\"shippingFee\":2.44},{\"benchmarkFlag\":false,\"deliveryLevel\":\"SLOWEST\",\"deliveryOptionCode\":\"AE_CN_SUPER_ECONOMY_G\",\"destination\":\"JP\",\"id\":\"12000056200201504_AE_CN_SUPER_ECONOMY_G_JP_1770891661854\",\"price\":4,\"reachable\":true,\"shippingCost\":3.46,\"shippingFee\":0.00}],\"height\":\"4.0\",\"length\":\"1.0\",\"logisticsAttribute\":[\"274526\"],\"propertyDTOList\":[{\"pText\":\"Size\",\"pid\":5,\"vText\":\"cesi\",\"vid\":-1767005346178},{\"pText\":\"Style\",\"pid\":327,\"vText\":\"wode\",\"vid\":-1767005642201},{\"pText\":\"Quantity\",\"pid\":967,\"vText\":\"9ge\",\"vid\":-1767005608977},{\"pText\":\"For vehicle model\",\"pid\":400032245,\"vText\":\"niude\",\"vid\":-1767005637504}],\"skuFinalUniqueKey\":\"5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504\",\"skuTags\":[2022549,299658,648839,84112,1976581,2028091,2028082,2028083,2028080,2028081,2028078,2006319,2028079,2028076,2028077,2028074,1966891,2028075,2028070,339135,1961383,2028068,2029860,2028069,2028066,2028067,2028065,2022111,526666,1837018,2030038,2023632,526940,2022090,381904,534878,2019016,2022088,2000201,2022089,1998022,274526,1959622,1998021,1098872,1975029,382058,1997553,1517927,2022126,2022127,2022124,1961321,2022122,2022123,273138,111478,2022121,2022118,2022119,2022117,2022114,2022115,2022112,2022113,2029665],\"weight\":\"0.3\",\"width\":\"2.0\"}]",

"taxType": "3pl"

}

]

##### 出参

采纳接口响应有以下几种类型：

1.类型一：正常链路回参告知创建的AI运费模板id及对应的skuUniqueKeyForISV，说明采纳成功可正常使用

2.类型二：回参包含needConfirmRateCardDeliveryList，代表当前采纳的结果中部分3PL线路需要商家确认价卡，ISV链路中需要将该信息提示给商家，并由商家确认后，再次调用采纳接口，并将该信息作为入参传入；

回参字段：needConfirmRateCardDeliveryList

入参字段：confirmRateCardDeliveryList

3.类型三：采纳失败，根据错误码分析原因

序号| 名称|   
| 字段类型| 描述| 特别说明  
---|---|---|---|---|---  
1| itemId|   
| Long| 商品id|   
  
2| freightId|   
| String| item运费模板id|   
  
3| freightName|   
| String| item运费模板名称|   
  
4| needConfirmRateCardDeliveryList|   
| List<OptionVO>| 需要确认价卡的线路|   
  
5|   
| label| String| 线路code| OptionVO对象内的字段  
6|   
| value| String| 线路名称  
7| skuResponseList|   
| List<SkuFreightResponse>| sku列表|   
  
8|   
| skuFinalUniqueKey| String| sku唯一键| SkuFreightResponse对象内的字段isv场景不用关注  
9|   
| freightId| Long| sku运费模板id| SkuFreightResponse对象内的字段  
10|   
| skuUniqueKeyForISV| String| isv场景下sku唯一标识| SkuFreightResponse对象内的字段sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接  
  
###### 出参范例

创建场景采纳成功返回：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_createFreightTemplate_response": {

"data": {

"itemId": "1005011697951083",

"freightId": "50167938019",

"skuResponseList": [

{

"skuFinalUniqueKey": "0_85000918",

"freightId": 50167938018,

"skuUniqueKeyForISV": "0_85000918"

}

],

"freightName": "智能运费模板_商品1005011697951083_1770879111323"

},

"success": true,

"request_id": "21012d8417708791110973922",

"_trace_id_": "21328e7a17708791103556629ed3b4"

}

}

编辑场景采纳成功返回：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_createFreightTemplate_response": {

"data": {

"itemId": "1005011670164551",

"freightId": "50167936023",

"skuResponseList": [

{

"skuFinalUniqueKey": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504",

"freightId": 50167936024,

"skuUniqueKeyForISV": "5_-1767005346178_327_-1767005642201_967_-1767005608977_400032245_-1767005637504"

}

],

"freightName": "智能运费模板_商品1005011670164551_1770881942989"

},

"success": true,

"request_id": "21012d8417708819427883952",

"_trace_id_": "0bbb10bf17708819423622626e49f9"

}

}

回参包含needConfirmRateCardDeliveryList的返回：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"success": true,

"data": {

"itemId": "1005010539052906",

"needConfirmRateCardDeliveryList": [

{

"label": "e邮宝",

"value": "EMS_ZX_ZX_US"

}

]

}

}

采纳失败返回

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{"success":false,"error":"System error"}

###### 常见错误码

序号| 错误场景| errorCode（错误码）| error（错误信息）| 特别说明  
---|---|---|---|---  
1| ISV入参校验错误| null| 具体的参数错误原因|   
  
2| 代码内部异常| System null| System error|   
  
  
### **3.3.3 商品域接口详细说明**

#### **价格任务相关**

aliexpress.product.price.task.detail| 查询价格诊断任务详情  
---|---  
aliexpress.product.price.line.calculate| 实时计算外露运费计费规则  
aliexpress.product.price.task.finish| 完成价格任务  
  
详细流程：

  1. 通过之前的已有接口aliexpress.product.task.product.list查询出价格任务拿到任务 ID、价格诊断详细 ID
  2. 调用aliexpress.product.price.task.detail查询价格任务详情，has_judgment为 true 表示存在价格诊断任务，false 表示无须处理。注意md5hash字段，需要完成任务的时候提交
  3. 渲染价格任务详情，根据new_logistics_template来渲染不同的页面
  4. true：表示使用了 AI 运费模板 需要渲染运费信息![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761223925-a5f18b68-3ee9-4a08-9cf1-ee160cea85ec.png)
  5. false：表示为普通模板，不需要渲染模板信息![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1772761224148-e3a2b208-7702-4d29-b35a-50550273769b.png)
  6. 针对new_logistics_template为 true 的场景，商家可以修改外露运费，此时需要调接口aliexpress.product.price.line.calculate实时计算外露运费计费规则
  7. 商家调整完成后调用aliexpress.product.price.task.finish接口将商家填写的数据传入，md5hash需要原样提交。



#### **运费模板任务、价格实时诊断相关**

aliexpress.product.freight.price.detail| 实时价格诊断  
---|---  
aliexpress.product.price.line.calculate| 实时计算外露运费计费规则  
aliexpress.product.freight.price.save| 更新运费模板线路外露运费  
aliexpress.product.freight.task.finish| 完成运费模板任务  
  
以下两个场景可以进行价格的实时诊断：

  1. 运费模板任务优化采纳 AI 模板成功后进行。
  2. 商品发布/编辑采纳 AI 模板后进行。



**运费模板任务流程：**

  1. 通过之前的已有接口aliexpress.product.task.product.list查询出运费模板任务拿到任务 ID
  2. 调用aliexpress.product.freight.price.detail获取价格诊断详情，需要传入 任务ID 标识是任务场景，has_judgment为 true 表示存在价格诊断，false 表示无须处理，不存在价格诊断则直接调用aliexpress.product.freight.task.finish完成任务
  3. 若存在诊断任务则渲染运费模板任务详情
  4. 商家可以修改外露运费，此时需要调接口aliexpress.product.price.line.calculate实时计算外露运费计费规则
  5. 商家调整完成后调用aliexpress.product.freight.task.finish接口将商家填写的数据传入完成任务



**商品发布流程**

  1. 调用aliexpress.product.freight.price.detail获取价格诊断详情，不需要传入 任务ID ，has_judgment为 true 表示存在价格诊断任务，false 表示无须处理，不存在价格任务则直接将货值、价格运费模板回填到商品发布页进行商品发布即可。
  2. 若存在诊断任务则渲染价格任务详情
  3. 商家可以修改外露运费，此时需要调接口aliexpress.product.price.line.calculate实时计算外露运费计费规则
  4. 商家调整完成后调用aliexpress.product.freight.price.save接口更新商家填写的外露运费，然后将货值、价格运费模板回填到商品发布页进行商品发布编辑即可。



#### **商品发布相关**

aliexpress.offer.product.post| 商品发布(新接口)  
---|---  
aliexpress.offer.product.edit| 商品编辑(新接口)  
aliexpress.offer.product.query| 商品信息查询  
aliexpress.postproduct.redefining.editaeproduct| 商品编辑(老接口)  
aliexpress.postproduct.redefining.postaeproduct| 商品发布(老接口)  
aliexpress.postproduct.redefining.findaeproductbyid| 商品信息查询  
aliexpress.offer.pop.choice.draft.post| 半托管一阶段新发  
aliexpress.draft.product.edit| 半托管一阶段草稿编辑  
  
SKU维度新增如下字段：

字段名| 描述| 示例| 规则  
---|---|---|---  
sku_freight_id| SKU维度运费模版ID当使用AI模版时必传，不使用AI模版不传即可| 1232131| 数值类型  
  
  


注意：当使用AI运费模版时，sku纬度的sku_freight_id和商品维度的freight_template_id都要传AI模板的ID

新增的校验规则：

当使用 AI 模板时如果变更了件重尺、物流属性，需要调表达接口重新生成 AI 运费模板，否则会报错。

**错误码：**

错误码| 错误含义  
---|---  
CHK_SKU_FREIGHT_TEMPLATE_NULL| SKU运费模板为空  
CHK_SKU_FREIGHT_NOT_ILEGAL| SKU运费模板不合法  
CHK_SKU_FREIGHT_TEMPLATE_SHIPFROM_NOT_MATCH| 只要 CN 发货地支持 AI 运费模板  
CHK_AI_FREIGHT_TEMPLATE_SKU_INFO_READONLY| 使用了 AI 运费模板不支持编辑 SKU 维度件重尺、物流属性、增加SKU  
  
### 3.3.4 场景串联出入参示例

详见文档：<https://alidocs.dingtalk.com/i/nodes/QG53mjyd800agdlKHl5wGPK586zbX04v>

# 4.Q＆A

1.

Q：偏好查询接口返回报错：QUERY_RESULT_EMPTY_BIZ_ERROR

A：这个错误表明目前这个商家偏好信息是空的，从来没有设置过。可以到web端商家后台设置后再重新请求。

设置商家偏好，必须要保存一下全店运费设置，才能获取到偏好设置。

  


2.

Q：可以指导一下这个加密方式吗？

compressedData在进行加密时，是将freightItemDTO、sellerIntentionDTO、scenarioBehaviorInfoDTO存在一个对象里面，然后将这个对象转换成json字符串，然后用这个json字符串进行加密得到compressedData吗？

A：是的，将freightItemDTO、sellerIntentionDTO、scenarioBehaviorInfoDTO存在jsonObject中，然后把jsonObject转成jsonString，最后对jsonString做压缩。

  


3.

Q：请求报错。

request_id : 0babf44d17732990091018611

eagleEyeId:213d7a9017732990089477206e78b6

A：错误信息：The request signature does not conform to platform standards

请求没过网关，被校验住了。检查一下签名信息，App Key、App Secret、Access Token这种。

  


4.

Q：aliexpress.freight.redefining.recommendFreightTemplate

这个接口的freightItemDTO一定要设置itemId吗？那我新增产品没有itemId的情况下怎么获取ai推荐模版？

A：必须要给，如果新增没有itemId，你们就自定义一个唯一值就行。

  


5.

Q：请求报错：不支持的场景

request_id : "21013e8417733680257347647"

_trace_id_ : "2167359d17733680256114506ef5d6"

A：

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1773646397352-dfe79394-13ed-47f3-b4c4-2cddc92c5810.png)

传错了场景参数，FULL_REFRESH你传成了ADOPT_FREIGHT_TEMPLATE。注意区分推荐接口和采纳接口的场景

Q：改成了FULL_REFRESH又是系统错误了

{ "error_response": { "code": "15", "type": "ISP", "sub_code": "SYSTEM_ERROR", "sub_msg": "系统错误", "msg": "Remote service error", "request_id": "2101579c17733685726296138", "_trace_id_ ": "216661c117733685724934921e222c" } }

A：可以参考文档中的推荐接口创建场景的入参范例。本次报错的原因是cateIds格式错了，解析报错了。recommendFreightTemplateError

java.lang.NumberFormatException: For input string: "["0","7","200001081","200001082","70805"]"。

把"["0","7","200001081","200001082","70805"]" 改成["0","7","200001081","200001082","70805"]就可以了，List<String>。范例里的可能内部转过了直接变成List<Long>了，你用List<String>也可以的

  


6.

Q：文档中好像没有canReplaceCountryDeliveryLevelDetailList字段的注解

A：canReplaceCountryDeliveryLevelDetailList没有就是用不到，不用关注。出参里的字段如果文档中没有特别说明和注解，那就是属于不需要关注的字段。

  


7.

Q：为什么我这个请求没有sku运费模板id呢（skuFreightId）

"request_id": "2102e18e17733714840394890",

"_trace_id_": "212c01e917733714839123943e6b07"

A：skuFreightId作为采纳接口的入参，不是必须的，如果在推荐接口的出参里有skuFreightId，就一并带过来，如果没有就可以不用传。

  


8.

Q：

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1773646397368-fa216b7b-e803-45a8-a20d-a02e8287157d.png)

这个可选线路的逻辑是什么？我看freightTemplateDetailList字段里面返回了很多的物流线路，但是点设置线路就这两个，他中间是有什么参数进行筛选的吗？

A：freightTemplateDetailList返回的是具体sku下的所有可达目的地的线路。 按照目的地（destination）+线路作为数据的唯一不重复主键。

我们页面上展示的维度你可以看到是按照SKU->目的地->线路等级（deliveryLevel）作展示的。页面上优先展示是具体目的国下具体某一个等级的推荐线路。

所谓推荐线路，特征是返回数据的freightTemplateDetail里有个字段recommendReasonTag，页面上优先展示的线路就是带这个字段的线路。

同一个等级下推荐线路只有一条。 但是可达线路不止一条，你点击设置线路出来的就是具体SKU下具体某个目的地的具体线路等级下的全部可选线路。

不过这个是我们现在页面的逻辑。 返回给你的数据是全数据，你们要怎么用怎么排列展示看你们自己。
