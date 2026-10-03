# Pop&半托管&全托管-HScode-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1830
- **Section**: All Announcements
- **docId**: 1830
- **Author**: WB607948
- **Last modified**: 2025-12-09 15:15:31
- **Views**: 10015

---

# 一、业务背景和价值

HS code税率编码为全球统一编码，不仅适用于美国，为欧盟等通用标准，但美国有10位准确率的要求；

速卖通现有HScode填写能力有单独税率代码页面支持，在新环境下，为保护商家美向成交订单，需要新发品也补充海关税率代码信息。目前已覆盖web发品端，isv侧要保持标准统一。

# 二、时间节奏

1、项目范围：全托管，半托管，POP

2、API上线时间：4月15日

3、ISV不改造对商家的具体影响：根据美国海关相关政策及要求，您的商品售卖美国应准确填报对应的HTSUS编码并基于该编码计税，请您确保新发品进行了编码完善和确认。如商家未完善将视为商家知悉并同意按照税率页面推荐展示的HTSUS编码进行申报并承担任何因此产生后果及责任，且如果平台因此遭受任何损害，平台有权追偿。

# 三、API及改动点

### 【注意事项】：

  1. API已在4月15日上线，同时开放平台发布API,ISV伙伴可以开始进行开发。
  2. ISV会有一个月的兼容期，**2025年5月16日前可以不传HsCode的信息，此时间后若isv未完成相关改造，则商家无法发布新商品。**
  3. 项目范围：pop/全托管/半托管业务身份都需要填写hscode。
  4. HSCODE生成逻辑：在商品完善标题、图片、类目、商品属性填写完成后，才可调用接口生成hscode。
  5. 第一次填写hscode成功后，后续编辑商品时若“标题、图片、类目、商品属性填”不变时hscode禁编，当更新了标题、图片、类目、商品属性四要素后才允许重新编辑hscode，从税务域重新推荐，商家也可以不更新直接发品。



### 时间轴：

### ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_时间轴1_1765260931216__mDPU.png)

### 主流程

#### 商品发布:POP、全托、半托

aliexpress.postproduct.redefining.editaeproduct

aliexpress.postproduct.redefining.postaeproduct

aliexpress.offer.product.post

aliexpress.offer.product.edit

aliexpress.offer.pop.choice.draft.post

aliexpress.draft.product.edit

aliexpress.choice.product.post

aliexpress.choice.product.edit

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_流程图2_1765260972821__moOb.png)

#### 商品渲染

aliexpress.offer.product.query

aliexpress.offer.draftproduct.get

aliexpress.postproduct.redefining.findaeproductbyid

aliexpress.choice.product.query

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_发品图3_1765261009910__6r5P.png)

  


#### 获取到完整的hsCode信息的方法

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_时序图1_1765261143575__ge4Z.png)

##   


## 商品域API列表

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
2| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
5| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
6| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
7| 新商品发布接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
8| 新商品编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
9| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
10| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，商品维度新增hscode字段  
  
11| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，商品扩展新增hscode字段  
12| 全托管编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，商品扩展新增hscode字段  
  
  


## 税务域API列表

**序号**| **场景类型**|  API需求说明| **ISV侧的方法**| **备注**| **ISV前置校验**| **ISV文档地址**  
---|---|---|---|---|---|---  
1| 编辑存量商品，在编辑了四要素之后, 可以重新打开组件，渲染组件页面内容(用于推荐品名)| by商品ID+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据scene="edit_4_fields"| aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo  
  
| 关于出参中propertyList字段和productNameProperty字段的用法，注意下：a、propertyList字段用于渲染组件的监管属性项和对应的属性值列表；b、productNameProperty字段是品名和对应值列表，用于在点击修改商品税率代码后，前端只展示品名和对应的值，取字段内容；点击修改前：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_修改前1_1765262978866__9NgL.png)点击修改后：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_修改后2_1765262990037__Oyzb.png)| ISV侧批量发品的时候，支持一次性调取多个品名（必须四个商品属性项：标题、类目、商品属性、主图，建议ISV侧校验有值，再来调用）| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo&methodType=GET/POST)  
2| 新增商品，发品页面点击设置海关监管属性，获取推荐的品名候选数据(用于推荐品名)| <by商品ID>(新发场景下可传"null")+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据入参中scene="new_product"  
3| 查询的批量版本| by自定义唯一码+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据scene ="new_product"支持批量调用能力单次入参最多查询10条数据| aliexpress.trade.tax.hscode.batchQueryRegulatoryAttributesInfo  
  
|   
| 预计4.17日更新  
4| 编辑海关编码时，输入相关的海关监管属性| 输入商品描述的关键词或者数字查询对应HSCODE和描述无需支持批量调用能力新发场景下没有itemId, 可传任意数字,如"888"| aliexpress.trade.tax.hscode.searchProductHscodeInfo  
  
  
| 入参中的hsCode和keyWords不可同时为非空或同时为空![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_选择图1_1765263051354__BpmB.png)|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.searchProductHscodeInfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.searchProductHscodeInfo&methodType=GET/POST)  
5| 10位hscode编码查询hscode+海关监管属性描述| 在searchProductHscodeInfo方法的基础上,输入10位税号,获得更加完整的信息入参中scene="new_product" 或 "edit_4_fields"| aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode  
  
  
| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_选择图2_1765263067497__72UO.png)|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode&methodType=GET/POST)  
6| 商家编辑每个层级的海关监管属性(逐级下拉)| <by商品ID> (新发商品可不传ID，编辑商品传商品ID)+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据入参某个层级的属性值,用于获取下一层级属性候选项入参中scene="new_product" 或 "edit_4_fields"tip:填完所有层级的海关监管属性,会到达最后一层级. 此时,会不再返回下一级属性候选项,只返回获取的hscode推荐值| aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions  
  
|   
|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions&methodType=GET/POST)  
  
  


  


  


## 商品域涉及接口

### 商品发布编辑相关接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
aliexpress.choice.product.post  
aliexpress.choice.product.edit  
  
入参的aeop_a_e_product字段新增hscode字段表示当前商品的hscode数据

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_字段图1_1765263135929__Fpu3.png)

数据格式如下,需要转成json字符串提交

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"hsCode": "6204495010",

"pvList": [

{

"valueId": "5580",

"valueName": "dress",

"propertyName": "品名",

"propertyId": "731"

},

{

"valueId": "1775",

"valueName": "Other Mixed Materials with >50% Cotton Content",

"propertyName": "材质",

"propertyId": "745"

},

{

"valueId": "1717",

"valueName": "Other Methods",

"propertyName": "织造方式",

"propertyId": "791"

}

],

"extendInfo": "{\"title_non_english\":false,\"hsCodeRecommendType\":\"accurate\"}"

}

字段含义

字段| 类型| 描述  
---|---|---  
hsCode| 字符串| 税务域返回或者商家填写的hscode  
pvList| 数组| 用户选择的海关属性信息  
extendInfo| json字符串| 税务域返回的扩展信息  
  
**0516后isv未升级的影响** ：不传hscode，则接口会直接报错。

  


==> 补充接口校验：

a、如果extendInfo中的source字段为空，则报错，错误码待定；

b、如果extendInfo中的hsCodeRecommendType字段为空，则报错，错误码待定；

  


### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.choice.product.query| 全托管店铺-查询单个商品详情  
  
出参的新增字段hscode表示当前商品的hscode信息，类型为Json字符串，需要转成json对象取值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_字段图2_1765263248119__rEGg.png)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"hsCode": "6204495010",

"pvList": [

{

"valueId": "5580",

"valueName": "dress",

"propertyName": "品名",

"propertyId": "731"

},

{

"valueId": "1775",

"valueName": "Other Mixed Materials with >50% Cotton Content",

"propertyName": "材质",

"propertyId": "745"

},

{

"valueId": "1717",

"valueName": "Other Methods",

"propertyName": "织造方式",

"propertyId": "791"

}

],

"productName": "dress",

"extendInfo": "{\"title_non_english\":false,\"hsCodeRecommendType\":\"accurate\"}"

}

字段| 类型| 描述  
---|---|---  
hsCode| 字符串| 税务域返回或者商家填写的hscode  
pvList| 数组| 用户选择的海关属性信息  
productName| 字符串| 页面展示的品名  
extendInfo| json字符串| 税务域返回的扩展信息，其中2个KEY如下：key = source, value = ISVkey = hsCodeRecommendType, value 如下：accurate，监管属性fuzzy，算法推荐fuzzy_classify，算法推荐accurate_classify，算法推荐seller_input，商家输入税号入  
  
  1.   




# 卖家工作台测试

测试类目：所有类目都支持

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台1_1765263385262__50ZI.png)

点击去设置

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台2_1765263395475__1bAc.png)

# 税务域注意事项(调用前必看)

## 1\. categoryList

### 1.1. "categoryName"字段 只能传英文

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台3_1765263483849__YnI3.png)

错误:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台4_1765263502794__K3nR.png)

### 1.2. isLeaf

categoryList中 "isLeaf"标识为true的类目是叶子类目，需要按照类目实际信息设置

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台5_1765263598491__kL1K.png)

错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台6_1765263614851__mCk9.png)

### 1.3. categoryList需设置完整的类目链路信息

类目信息应该按照一级类目，二级类目，三级类目， 四级类目，五级类目这样, 从父到子来排列后进行传递.

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台7_1765263624814__rKc2.png)

错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台8_1765263635523__GC6w.png)

## 2\. elementMap的key和value只能传英文

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台9_1765263650020__TwKe.png)

  


错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台10_1765263657629__mc7y.png)

## 3\. selectRegulatoryAttributesOptions方法(逐级下拉)

### 3.1. selectedPropertyValueList

selectRegulatoryAttributesOptions中对于入参的selectedPropertyValueList,有两个要点

1.

selectedPropertyValueList不能为空列表，即不能value值传递[]

2.

selectedPropertyValueList中的元素中的valueName不能为空,他代表选中的值

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台11_1765263822113__77SE.png)

错误示例

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台12_1765263854040__R19m.png)

3.

获取品名或者是通过品名逐级获取监管属性时，selectedPropertyValueList本身没有信息，但是请求中selectedPropertyValueList和selectedPropertyValueListJson仍要保证任意一个传递数据，value值可使用如下示例：

selected_property_value_list:[{"multi_lang_value_name":"null","multi_lang_property_name":"null","value_id":"null","value_name":"null","property_id":"null","property_name":"null"}]

selected_property_value_list_json：null

  


  


# 税务域FAQ

### 1.1. 为什么同样的税率代码,对应的下拉的监管属性可以不同

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台13_1765263939037__hYit.png)

A: 首先, 10位税号与品名监管属性的关系可以类似于树结构去理解.

这里左侧是逐渐下拉得到的最终hscode的样式, 右侧是直接输入10位税号后再自己勾选监管属性得到的样子.

其中这里的逐级下拉和10位税号检索的区别在于:

海关监管属性维护方式：

1\. 用户在“税率代码”直接录入税号，并维护税号对应所需的监管属性

2\. 用户下拉选择“品名”并根据系统推荐的监管属性项选择相应的值，系统会根据选择的监管属性值推荐税号

### 1.2. queryRegulatoryAttributesInfo方法会返回hsCode吗?

不会, 新发和编辑两种场景下都不会

### 1.3. 输入十位税号场景, 需要传递四要素吗?

queryRegulatoryAttributesInfoWithHsCode中, 四要素当前是需要传递的.

虽然总体是按照十位税号来出参, 但是四要素当前依然需要传递.

### 1.4. 查询商品税率代码入参需要传递itemId, 新发品时没有itemId怎么办?

searchProductHscodeInfo方法中, 新发品没有itemId时, 可以传递任意数字, 例如"888".

  


# 税务域调用示例

## 多语言说明

字段示例| 前端处理逻辑  
---|---  
"multiLangValueName": "Ab车轮" | 前端判断页面是否是英文  
1、非英文场景下，返回该字段,前端进行拼接；拼接格式:书籍(book)2、en_US，则该字段为空, 此时不做任何拼接  
  
  
  
  
"multiLangPropertyName": "品名",   
  
"multiLangHsCodeDesc":"对应的翻译的内容"  
"languageName":"en_US",   
| 主要是提供给ISV对propertyName字段的语言说明，默认：en_US  
  
  


### 属性名和属性值多语言示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"api": "mtop.ae.merchant.hscode.queryregulatoryattributesinfo",

"data": {

"data": {

"extendInfo": {

"hsCodeRecommendType": "fuzzy",

"source": "web"

},

"hsCode": "8518301000",

"languageName": "zh_CN",

"productNameProperty": {

"multiLangPropertyName": "品名",

"propertyId": "731",

"propertyName": "Product name",

"propertyValueList": [

{

"multiLangValueName": "耳机",

"valueId": "5054",

"valueName": "Earphones"

},

{

"multiLangValueName": "耳塞机",

"valueName": "earphones"

},

{

"multiLangValueName": "耳机",

"valueName": "headphones"

}

]

},

"propertyList": [

{

"multiLangPropertyName": "品名",

"propertyId": "731",

"propertyName": "Product name",

"propertyValueList": [

{

"multiLangValueName": "耳机",

"valueId": "5054",

"valueName": "Earphones"

},

{

"multiLangValueName": "耳塞机",

"valueName": "earphones"

},

{

"multiLangValueName": "耳机",

"valueName": "headphones"

}

]

}

],

"selectedPropertyValueList": [

  


]

}

},

"ret": [

"SUCCESS::调用成功"

],

"v": "1.0"

}

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片132_1765264015637__kw3j.png) ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台14_1765264043387__h2se.png)

  


hsCode描述示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"api": "mtop.ae.merchant.hscode.search",

"data": {

"data": [

{

"hsCode": "2801100000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Chlorine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氯"

},

{

"hsCode": "2801200000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Iodine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 碘"

},

{

"hsCode": "2801301000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Fluorine; bromine: Fluorine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氟；溴： 氟"

},

{

"hsCode": "2801302000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Fluorine; bromine: Bromine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氟；溴： 溴（单质）"

},

{

"hsCode": "2802000000",

"hsCodeDesc": "Sulfur, sublimed or precipitated; colloidal sulfur",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "升华硫、沉淀硫及胶体硫"

}

]

},

"ret": [

"SUCCESS::调用成功"

],

"v": "1.0"

}

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台15_1765264077246__5tFi.png)

  


## 扩展字段说明

需要注意返回结果的扩展字段extendInfo的处理，涉及到方法如下：

1、queryRegulatoryAttributesInfo

2、selectRegulatoryAttributesOptions

  


该方法的返回结果都会包含extendInfo，例如：

"extendInfo": { "hsCodeRecommendType": "seller_input", "source": "web"}

  


在新发商品或编辑商品，需要将扩展字段的内容原封不动写入提交接口的hscode大字段中，详细可以参考

：[商品发布编辑相关接口](https://www.yuque.com/xinghui-acymr/zug5gc/rg4vg2as37c3f53b#MDHin)

## queryRegulatoryAttributesInfo方法

### 新发商品

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "6",

"categoryName": "Home Appliances",

"isLeaf": false

},

{

"categoryId": "200165142",

"categoryName": "Personal Care Appliances",

"isLeaf": false

},

{

"categoryId": "3314",

"categoryName": "Electric Shavers",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":6,\"categoryName\":\"Home Appliances\",\"isLeaf\":false},{\"categoryId\":200165142,\"categoryName\":\"Personal Care Appliances\",\"isLeaf\":false},{\"categoryId\":3314,\"categoryName\":\"Electric Shavers\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/S28a602ea548c444fac2bd0f8a4e1f6fcm.jpg",

"itemId": "1005008821903359",

"language": "zh_CN",

"scene": "new_product",

"title": "test",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 200042360,

"elementMap": {

"Brand Name": "other",

"Gender": "Male",

"Hign-concerned Chemical": "None",

"Item Type": "Electric Shaver",

"Origin": "Mainland China",

"Power Type": "Battery"

},

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "compasses",

"multiLangValueName": "指南针"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "compasses",

"multiLangValueName": "指南针"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": "zh_CN",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "fuzzy_classify",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 编辑已有商品

场景为edit_4_fields,出入参结构同上一致.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "21",

"categoryName": "Office & School Supplies",

"isLeaf": false

},

{

"categoryId": "100003155",

"categoryName": "Notebooks & Writing Pads",

"isLeaf": false

},

{

"categoryId": "200001789",

"categoryName": "Planners",

"isLeaf": true

}

],

"categoryListJson": "[ { \"categoryId\": 21, \"categoryName\": \"Office & School Supplies\", \"isLeaf\": false }, { \"categoryId\": 100003155, \"categoryName\": \"Notebooks & Writing Pads\", \"isLeaf\": false }, { \"categoryId\": 200001789, \"categoryName\": \"Planners\", \"isLeaf\": true } ]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sddaa8f989f3d4702b162dc9a2f2f29f9g.jpg",

"itemId": "1005008802410143",

"language": "zh_CN",

"scene": "edit_4_fields",

"title": "jx test cn and not cn",

"taxType": "DUTY",

"hsCode": "null",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Origin": "De(origin)"

},

"source": "ISV",

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": "zh_CN",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "ISV"

}

},

"error": null,

"errorCode": null

}

## batchQueryRegulatoryAttributesInfo方法

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"categoryList": [

{

"categoryId": "15",

"categoryName": "Home & Garden",

"isLeaf": false

},

{

"categoryId": "1541",

"categoryName": "Home Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200041145",

"categoryName": "Kitchen Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200042150",

"categoryName": "Bags & Baskets",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":15,\"categoryName\":\"Home & Garden\",\"isLeaf\":false},{\"categoryId\":1541,\"categoryName\":\"Home Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200041145,\"categoryName\":\"Kitchen Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200042150,\"categoryName\":\"Bags & Baskets\",\"isLeaf\":true}]",

"imageUrl": "https://ae01.alicdn.com/kf/Sb41220665ad947b1b49d7ae86edd57cbg.jpg",

"itemId": "1005008803312771",

"language": "zh_CN",

"scene": "new_product",

"title": "kitchen Microwave Potato Cooke Cooker Bag Baked Patata Microwave Cooking Potato Bag Microwave Oven Potato Storage bag",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 6001277093,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Material": "Non-Woven Fabric",

"Origin": "Mainland China"

},

"source": "isv",

"uniqueSeq": "test00000001",

"extendInfo": {

"title_non_english": "false"

}

},

{

"categoryList": [

{

"categoryId": "15",

"categoryName": "Home & Garden",

"isLeaf": false

},

{

"categoryId": "1541",

"categoryName": "Home Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200041145",

"categoryName": "Kitchen Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200042150",

"categoryName": "Bags & Baskets",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":15,\"categoryName\":\"Home & Garden\",\"isLeaf\":false},{\"categoryId\":1541,\"categoryName\":\"Home Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200041145,\"categoryName\":\"Kitchen Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200042150,\"categoryName\":\"Bags & Baskets\",\"isLeaf\":true}]",

"imageUrl": "https://ae01.alicdn.com/kf/Sb41220665ad947b1b49d7ae86edd57cbg.jpg",

"itemId": "1005008803312771",

"language": "zh_CN",

"scene": "new_product",

"title": "kitchen Microwave Potato Cooke Cooker Bag Baked Patata Microwave Cooking Potato Bag Microwave Oven Potato Storage bag",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 6001277093,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Material": "Non-Woven Fabric",

"Origin": "Mainland China"

},

"source": "isv",

"uniqueSeq": "test00000002",

"extendInfo": {

"title_non_english": "false"

}

}

]

{

"success": true,

"data": [

{

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": "zh_CN",

"uniqueSeq": "test00000001",

"extendInfo": {

"source": "isv"

}

},

{

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": "zh_CN",

"uniqueSeq": "test00000002",

"extendInfo": {

"source": "isv"

}

}

],

"error": null,

"errorCode": null

}

## searchProductHscodeInfo方法

tip:入参中的hsCode和keyWords不可同时为非空或同时为空.

### 检索hsCode

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"productId": "1005008819574071",

"keyWords": null,

"hsCode": "12",

"taxType": "DUTY",

"language": "zh_CN"

}

{

"success": true,

"data": [

{

"hsCode": "1201100000",

"hsCodeDesc": "Soybeans, whether or not broken: Seed",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 种子",

"languageName": "zh_CN"

},

{

"hsCode": "1201900005",

"hsCodeDesc": "Soybeans, whether or not broken: Other Seeds of a kind used as oil stock",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 用作油料的种子",

"languageName": "zh_CN"

},

{

"hsCode": "1201900010",

"hsCodeDesc": "Soybeans, whether or not broken: Other Other: Certified organic",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 其他:有机认证",

"languageName": "zh_CN"

},

{

"hsCode": "1201900090",

"hsCodeDesc": "Soybeans, whether or not broken: Other Other: Other",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 其他: 其他",

"languageName": "zh_CN"

},

{

"hsCode": "1202300500",

"hsCodeDesc": "Peanuts (ground-nuts), not roasted or otherwise cooked, whether or not shelled or broken: Seed: Described in general note 15 of the tariff schedule and entered pursuant to its provisions",

"multiLangHsCodeDesc": "花生（碎花生）,未经烘烤或以其他方式煮熟,不论是否去壳或破碎: 种子: 关税表第 15 号总注中所述,并根据其规定进入",

"languageName": "zh_CN"

}

],

"error": null,

"errorCode": null

}

### 检索文本

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"productId": "1005008389489180",

"keyWords": "吃",

"hsCode": null,

"taxType": "DUTY",

"language": "zh_CN"

}

{

"success": true,

"data": [

{

"hsCode": "6912004100",

"hsCodeDesc": "Ceramic tableware, kitchenware, other household articles and toilet articles, other than of porcelain or china: Tableware and kitchenware: Other: Other: Other: Steins with permanently attached pewter lids; candy boxes, decanters, punch bowls, pretzel dishes, tidbit dishes, tiered servers, bonbon dishes, egg cups, spoons and spoon rests, oil and vinegar sets, tumblers and salt and pepper shaker sets",

"multiLangHsCodeDesc": "陶瓷餐具、厨房用具、其他家用用品用品和盥洗用品，瓷器或瓷器除外： 其他餐具及厨房用具：其他：其他：其他：带固定锡盖的啤酒杯、糖果盒、醒酒器、酒盅、椒盐碟、小吃碟、多层点心盘、糖果盘、蛋杯、勺子及勺架、油醋瓶套装、水杯以及盐和胡椒瓶套装",

"languageName": "zh_CN"

}

],

"error": null,

"errorCode": null

}

###   


## queryRegulatoryAttributesInfoWithHsCode方法

### 编辑已有商品

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "200001075",

"categoryName": "Special Category",

"isLeaf": false

},

{

"categoryId": "200001621",

"categoryName": "Giveaways",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":200001075,\"categoryName\":\"Special Category\",\"isLeaf\":false},{\"categoryId\":200001621,\"categoryName\":\"Giveaways\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Ab38515b631714a7c981b5f9f597d4153h.png",

"itemId": "1005008814444084",

"language": "en_US",

"scene": "edit_4_fields",

"title": "11pmsleep test products202504131630 Please do not delete",

"taxType": "DUTY",

"hsCode": "2202100020",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "other",

"Origin": "AE(Origin)"

},

"source": null,

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "2202100020",

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "test products",

"multiLangValueName": "test products"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Water",

"multiLangValueName": "Water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " mineral water",

"multiLangValueName": " mineral water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " sparkling water",

"multiLangValueName": " sparkling water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " sugar-sweetened water",

"multiLangValueName": " sugar-sweetened water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " water with sweeteners",

"multiLangValueName": " water with sweeteners"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "test products",

"multiLangValueName": "test products"

}

]

},

{

"propertyId": "759",

"propertyName": "Ingredients",

"multiLangPropertyName": "成分",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "high-intensity sweetener",

"multiLangValueName": "high-intensity sweetener"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " aspartame",

"multiLangValueName": " aspartame"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " saccharin",

"multiLangValueName": " saccharin"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "other"

}

]

},

{

"propertyId": "1004",

"propertyName": "type",

"multiLangPropertyName": "类型",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Carbonated soft drinks",

"multiLangValueName": "Carbonated soft drinks"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "other"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": null,

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "seller_input",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 新发商品

场景为new_product,出入参结构同上一致.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "21",

"categoryName": "Office & School Supplies",

"isLeaf": false

},

{

"categoryId": "100003155",

"categoryName": "Notebooks & Writing Pads",

"isLeaf": false

},

{

"categoryId": "200001789",

"categoryName": "Planners",

"isLeaf": true

}

],

"categoryListJson": "[ { \"categoryId\": 21, \"categoryName\": \"Office & School Supplies\", \"isLeaf\": false }, { \"categoryId\": 100003155, \"categoryName\": \"Notebooks & Writing Pads\", \"isLeaf\": false }, { \"categoryId\": 200001789, \"categoryName\": \"Planners\", \"isLeaf\": true } ]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc26363bb4cd7461685020260dc3accb1h.jpg",

"itemId": "1005008551953038",

"language": "zh_CN",

"scene": "new_product",

"title": "jx test cn and not cn",

"taxType": "DUTY",

"hsCode": "2101112126",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Origin": "Mainland China"

},

"source": "ISV",

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "2101112126",

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "coffee",

"multiLangValueName": "咖啡"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

{

"propertyId": "759",

"propertyName": "Ingredients",

"multiLangPropertyName": "成分",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Unflavored",

"multiLangValueName": "未加香料"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "955",

"propertyName": "Processing method",

"multiLangPropertyName": "加工方式",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Uncaffeinated",

"multiLangValueName": "未脱咖啡因"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "958",

"propertyName": "Status",

"multiLangPropertyName": "状态",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Packaging for retail",

"multiLangValueName": "包装用于零售"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "1003",

"propertyName": "Kind",

"multiLangPropertyName": "种类",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "instant coffee",

"multiLangValueName": "速溶咖啡"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "1004",

"propertyName": "type",

"multiLangPropertyName": "类型",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Extracts",

"multiLangValueName": "浸膏"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " essences",

"multiLangValueName": "精华"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " concentrates",

"multiLangValueName": "以浓缩物为基础的制剂"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

}

],

"selectedPropertyValueList": [

  


],

"languageName": null,

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "seller_input",

"source": "ISV"

}

},

"error": null,

"errorCode": null

}

## selectRegulatoryAttributesOptions方法

### 编辑已有商品

#### 逐级下拉场景

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "44",

"categoryName": "Consumer Electronics",

"isLeaf": false

},

{

"categoryId": "200003803",

"categoryName": "Smart Electronics",

"isLeaf": false

},

{

"categoryId": "200003807",

"categoryName": "Wearable Devices",

"isLeaf": false

},

{

"categoryId": "200003487",

"categoryName": "Smart Watches",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":44,\"categoryName\":\"Consumer Electronics\",\"isLeaf\":false},{\"categoryId\":200003803,\"categoryName\":\"Smart Electronics\",\"isLeaf\":false},{\"categoryId\":200003807,\"categoryName\":\"Wearable Devices\",\"isLeaf\":false},{\"categoryId\":200003487,\"categoryName\":\"Smart Watches\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc4dacb10563a4b39b3db6d432c2e875cB.jpg",

"itemId": "1005008819574049",

"language": "en_US",

"title": "123321",

"taxType": "DUTY",

"selectedPropertyValueList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": "3468",

"valueName": "Smart watch",

"multiLangValueName": "Smart watch"

},

{

"propertyId": "659",

"propertyName": "Whether Network Connectable",

"multiLangPropertyName": "Whether Network Connectable",

"valueId": "2388",

"valueName": "no",

"multiLangValueName": "no"

}

],

"selectedPropertyValueListJson": "[{\"valueId\":\"3468\",\"valueName\":\"Smart watch\",\"propertyName\":\"Product name\",\"propertyId\":\"731\",\"multiLangPropertyName\":\"Product name\",\"multiLangValueName\":\"Smart watch\"},{\"valueId\":\"2388\",\"valueName\":\"no\",\"propertyName\":\"Whether Network Connectable\",\"propertyId\":\"659\",\"multiLangPropertyName\":\"Whether Network Connectable\",\"multiLangValueName\":\"no\"}]",

"sellerId": 200042360,

"scene": "edit_4_fields",

"elementMap": {

"Activity Tracked": "other",

"Application Age Group": "kids",

"Battery Capacity": "300-450mah",

"Bluetooth-compatible Version": "3.0 and 5.1BLE dual mode",

"Brand Name": "other",

"Category": "Smart Watches",

"Compatibility": "ios",

"Function": "Shock Resistant",

"GPS": "No",

"Hign-concerned Chemical": "None",

"Language": "English",

"Mechanism": "No",

"Metrics measured": "Heart Rate Monitor",

"Multiple Dials": "Yes",

"Network Mode": "2G",

"Origin": "Hk(origin)",

"RAM": "6G",

"ROM": "128MB",

"Rear Camera": "1.3MP",

"SIM Card Available": "No",

"Screen Material": "LCD",

"Screen Shape": "SQUARE",

"System": "Android Wear",

"Type": "On Wrist",

"Voice assistant built-in": "YES",

"Waterproof Grade": "Professional Waterproof"

},

"source": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": null

},

"propertyList": [

{

"propertyId": "767",

"propertyName": "Intended Use",

"multiLangPropertyName": "Intended Use",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "1461",

"valueName": "Health Monitoring",

"multiLangValueName": "Health Monitoring"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "1019",

"valueName": "GPS Positioning",

"multiLangValueName": "GPS Positioning"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "2640",

"valueName": "Multipurpose",

"multiLangValueName": "Multipurpose"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "9970",

"valueName": "Other",

"multiLangValueName": "Other"

}

]

}

],

"selectedPropertyValueList": null,

"languageName": "en_US",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "web"

}

},

"error": null,

"errorCode": null

}

#### 下拉到最后层级场景

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "44",

"categoryName": "Consumer Electronics",

"isLeaf": false

},

{

"categoryId": "200003803",

"categoryName": "Smart Electronics",

"isLeaf": false

},

{

"categoryId": "200003807",

"categoryName": "Wearable Devices",

"isLeaf": false

},

{

"categoryId": "200003487",

"categoryName": "Smart Watches",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":44,\"categoryName\":\"Consumer Electronics\",\"isLeaf\":false},{\"categoryId\":200003803,\"categoryName\":\"Smart Electronics\",\"isLeaf\":false},{\"categoryId\":200003807,\"categoryName\":\"Wearable Devices\",\"isLeaf\":false},{\"categoryId\":200003487,\"categoryName\":\"Smart Watches\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc4dacb10563a4b39b3db6d432c2e875cB.jpg",

"itemId": "1005008819574049",

"language": "en_US",

"title": "123321",

"taxType": "DUTY",

"selectedPropertyValueList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": "3468",

"valueName": "Smart watch",

"multiLangValueName": "Smart watch"

},

{

"propertyId": "659",

"propertyName": "Whether Network Connectable",

"multiLangPropertyName": "Whether Network Connectable",

"valueId": "2388",

"valueName": "no",

"multiLangValueName": "no"

},

{

"propertyId": "767",

"propertyName": "Intended Use",

"multiLangPropertyName": "Intended Use",

"valueId": "1461",

"valueName": "Health Monitoring",

"multiLangValueName": "Health Monitoring"

}

],

"selectedPropertyValueListJson": "[{\"valueId\":\"3468\",\"valueName\":\"Smart watch\",\"propertyName\":\"Product name\",\"propertyId\":\"731\",\"multiLangPropertyName\":\"Product name\",\"multiLangValueName\":\"Smart watch\"},{\"valueId\":\"2388\",\"valueName\":\"no\",\"propertyName\":\"Whether Network Connectable\",\"propertyId\":\"659\",\"multiLangPropertyName\":\"Whether Network Connectable\",\"multiLangValueName\":\"no\"},{\"valueId\":\"1461\",\"valueName\":\"Health Monitoring\",\"propertyName\":\"Intended Use\",\"propertyId\":\"767\",\"multiLangPropertyName\":\"Intended Use\",\"multiLangValueName\":\"Health Monitoring\"}]",

"sellerId": 200042360,

"scene": "edit_4_fields",

"elementMap": {

"Activity Tracked": "other",

"Application Age Group": "kids",

"Battery Capacity": "300-450mah",

"Bluetooth-compatible Version": "3.0 and 5.1BLE dual mode",

"Brand Name": "other",

"Category": "Smart Watches",

"Compatibility": "ios",

"Function": "Shock Resistant",

"GPS": "No",

"Hign-concerned Chemical": "None",

"Language": "English",

"Mechanism": "No",

"Metrics measured": "Heart Rate Monitor",

"Multiple Dials": "Yes",

"Network Mode": "2G",

"Origin": "Hk(origin)",

"RAM": "6G",

"ROM": "128MB",

"Rear Camera": "1.3MP",

"SIM Card Available": "No",

"Screen Material": "LCD",

"Screen Shape": "SQUARE",

"System": "Android Wear",

"Type": "On Wrist",

"Voice assistant built-in": "YES",

"Waterproof Grade": "Professional Waterproof"

},

"source": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "9031808085",

"productNameProperty": {

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": null

},

"propertyList": [

  


],

"selectedPropertyValueList": null,

"languageName": "en_US",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 新发商品

场景为edit_4_fields,出参同上一致.

#

---

## 中文原文

# 一、业务背景和价值

HS code税率编码为全球统一编码，不仅适用于美国，为欧盟等通用标准，但美国有10位准确率的要求；

速卖通现有HScode填写能力有单独税率代码页面支持，在新环境下，为保护商家美向成交订单，需要新发品也补充海关税率代码信息。目前已覆盖web发品端，isv侧要保持标准统一。

# 二、时间节奏

1、项目范围：全托管，半托管，POP

2、API上线时间：4月15日

3、ISV不改造对商家的具体影响：根据美国海关相关政策及要求，您的商品售卖美国应准确填报对应的HTSUS编码并基于该编码计税，请您确保新发品进行了编码完善和确认。如商家未完善将视为商家知悉并同意按照税率页面推荐展示的HTSUS编码进行申报并承担任何因此产生后果及责任，且如果平台因此遭受任何损害，平台有权追偿。

# 三、API及改动点

### 【注意事项】：

  1. API已在4月15日上线，同时开放平台发布API,ISV伙伴可以开始进行开发。
  2. ISV会有一个月的兼容期，**2025年5月16日前可以不传HsCode的信息，此时间后若isv未完成相关改造，则商家无法发布新商品。**
  3. 项目范围：pop/全托管/半托管业务身份都需要填写hscode。
  4. HSCODE生成逻辑：在商品完善标题、图片、类目、商品属性填写完成后，才可调用接口生成hscode。
  5. 第一次填写hscode成功后，后续编辑商品时若“标题、图片、类目、商品属性填”不变时hscode禁编，当更新了标题、图片、类目、商品属性四要素后才允许重新编辑hscode，从税务域重新推荐，商家也可以不更新直接发品。



### 时间轴：

### ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_时间轴1_1765260931216__mDPU.png)

### 主流程

#### 商品发布:POP、全托、半托

aliexpress.postproduct.redefining.editaeproduct

aliexpress.postproduct.redefining.postaeproduct

aliexpress.offer.product.post

aliexpress.offer.product.edit

aliexpress.offer.pop.choice.draft.post

aliexpress.draft.product.edit

aliexpress.choice.product.post

aliexpress.choice.product.edit

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_流程图2_1765260972821__moOb.png)

#### 商品渲染

aliexpress.offer.product.query

aliexpress.offer.draftproduct.get

aliexpress.postproduct.redefining.findaeproductbyid

aliexpress.choice.product.query

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_发品图3_1765261009910__6r5P.png)

  


#### 获取到完整的hsCode信息的方法

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_时序图1_1765261143575__ge4Z.png)

##   


## 商品域API列表

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
2| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
5| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
6| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
7| 新商品发布接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
8| 新商品编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
9| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，商品维度新增hscode字段  
  
10| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，商品维度新增hscode字段  
  
11| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，商品扩展新增hscode字段  
12| 全托管编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，商品扩展新增hscode字段  
  
  


## 税务域API列表

**序号**| **场景类型**|  API需求说明| **ISV侧的方法**| **备注**| **ISV前置校验**| **ISV文档地址**  
---|---|---|---|---|---|---  
1| 编辑存量商品，在编辑了四要素之后, 可以重新打开组件，渲染组件页面内容(用于推荐品名)| by商品ID+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据scene="edit_4_fields"| aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo  
  
| 关于出参中propertyList字段和productNameProperty字段的用法，注意下：a、propertyList字段用于渲染组件的监管属性项和对应的属性值列表；b、productNameProperty字段是品名和对应值列表，用于在点击修改商品税率代码后，前端只展示品名和对应的值，取字段内容；点击修改前：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_修改前1_1765262978866__9NgL.png)点击修改后：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_修改后2_1765262990037__Oyzb.png)| ISV侧批量发品的时候，支持一次性调取多个品名（必须四个商品属性项：标题、类目、商品属性、主图，建议ISV侧校验有值，再来调用）| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfo&methodType=GET/POST)  
2| 新增商品，发品页面点击设置海关监管属性，获取推荐的品名候选数据(用于推荐品名)| <by商品ID>(新发场景下可传"null")+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据入参中scene="new_product"  
3| 查询的批量版本| by自定义唯一码+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据scene ="new_product"支持批量调用能力单次入参最多查询10条数据| aliexpress.trade.tax.hscode.batchQueryRegulatoryAttributesInfo  
  
|   
| 预计4.17日更新  
4| 编辑海关编码时，输入相关的海关监管属性| 输入商品描述的关键词或者数字查询对应HSCODE和描述无需支持批量调用能力新发场景下没有itemId, 可传任意数字,如"888"| aliexpress.trade.tax.hscode.searchProductHscodeInfo  
  
  
| 入参中的hsCode和keyWords不可同时为非空或同时为空![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_选择图1_1765263051354__BpmB.png)|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.searchProductHscodeInfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.searchProductHscodeInfo&methodType=GET/POST)  
5| 10位hscode编码查询hscode+海关监管属性描述| 在searchProductHscodeInfo方法的基础上,输入10位税号,获得更加完整的信息入参中scene="new_product" 或 "edit_4_fields"| aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode  
  
  
| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_选择图2_1765263067497__72UO.png)|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode&methodType=GET/POST)  
6| 商家编辑每个层级的海关监管属性(逐级下拉)| <by商品ID> (新发商品可不传ID，编辑商品传商品ID)+商品标题+商品主图链接+商品属性+商品类目 获取推荐的品名候选数据入参某个层级的属性值,用于获取下一层级属性候选项入参中scene="new_product" 或 "edit_4_fields"tip:填完所有层级的海关监管属性,会到达最后一层级. 此时,会不再返回下一级属性候选项,只返回获取的hscode推荐值| aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions  
  
|   
|   
| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=21451&path=aliexpress.trade.tax.hscode.selectRegulatoryAttributesOptions&methodType=GET/POST)  
  
  


  


  


## 商品域涉及接口

### 商品发布编辑相关接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
aliexpress.choice.product.post  
aliexpress.choice.product.edit  
  
入参的aeop_a_e_product字段新增hscode字段表示当前商品的hscode数据

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_字段图1_1765263135929__Fpu3.png)

数据格式如下,需要转成json字符串提交

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"hsCode": "6204495010",

"pvList": [

{

"valueId": "5580",

"valueName": "dress",

"propertyName": "品名",

"propertyId": "731"

},

{

"valueId": "1775",

"valueName": "Other Mixed Materials with >50% Cotton Content",

"propertyName": "材质",

"propertyId": "745"

},

{

"valueId": "1717",

"valueName": "Other Methods",

"propertyName": "织造方式",

"propertyId": "791"

}

],

"extendInfo": "{\"title_non_english\":false,\"hsCodeRecommendType\":\"accurate\"}"

}

字段含义

字段| 类型| 描述  
---|---|---  
hsCode| 字符串| 税务域返回或者商家填写的hscode  
pvList| 数组| 用户选择的海关属性信息  
extendInfo| json字符串| 税务域返回的扩展信息  
  
**0516后isv未升级的影响** ：不传hscode，则接口会直接报错。

  


==> 补充接口校验：

a、如果extendInfo中的source字段为空，则报错，错误码待定；

b、如果extendInfo中的hsCodeRecommendType字段为空，则报错，错误码待定；

  


### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.choice.product.query| 全托管店铺-查询单个商品详情  
  
出参的新增字段hscode表示当前商品的hscode信息，类型为Json字符串，需要转成json对象取值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_字段图2_1765263248119__rEGg.png)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"hsCode": "6204495010",

"pvList": [

{

"valueId": "5580",

"valueName": "dress",

"propertyName": "品名",

"propertyId": "731"

},

{

"valueId": "1775",

"valueName": "Other Mixed Materials with >50% Cotton Content",

"propertyName": "材质",

"propertyId": "745"

},

{

"valueId": "1717",

"valueName": "Other Methods",

"propertyName": "织造方式",

"propertyId": "791"

}

],

"productName": "dress",

"extendInfo": "{\"title_non_english\":false,\"hsCodeRecommendType\":\"accurate\"}"

}

字段| 类型| 描述  
---|---|---  
hsCode| 字符串| 税务域返回或者商家填写的hscode  
pvList| 数组| 用户选择的海关属性信息  
productName| 字符串| 页面展示的品名  
extendInfo| json字符串| 税务域返回的扩展信息，其中2个KEY如下：key = source, value = ISVkey = hsCodeRecommendType, value 如下：accurate，监管属性fuzzy，算法推荐fuzzy_classify，算法推荐accurate_classify，算法推荐seller_input，商家输入税号入  
  
  1.   




# 卖家工作台测试

测试类目：所有类目都支持

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台1_1765263385262__50ZI.png)

点击去设置

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台2_1765263395475__1bAc.png)

# 税务域注意事项(调用前必看)

## 1\. categoryList

### 1.1. "categoryName"字段 只能传英文

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台3_1765263483849__YnI3.png)

错误:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台4_1765263502794__K3nR.png)

### 1.2. isLeaf

categoryList中 "isLeaf"标识为true的类目是叶子类目，需要按照类目实际信息设置

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台5_1765263598491__kL1K.png)

错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台6_1765263614851__mCk9.png)

### 1.3. categoryList需设置完整的类目链路信息

类目信息应该按照一级类目，二级类目，三级类目， 四级类目，五级类目这样, 从父到子来排列后进行传递.

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台7_1765263624814__rKc2.png)

错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台8_1765263635523__GC6w.png)

## 2\. elementMap的key和value只能传英文

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台9_1765263650020__TwKe.png)

  


错误示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台10_1765263657629__mc7y.png)

## 3\. selectRegulatoryAttributesOptions方法(逐级下拉)

### 3.1. selectedPropertyValueList

selectRegulatoryAttributesOptions中对于入参的selectedPropertyValueList,有两个要点

1.

selectedPropertyValueList不能为空列表，即不能value值传递[]

2.

selectedPropertyValueList中的元素中的valueName不能为空,他代表选中的值

正确示例:

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台11_1765263822113__77SE.png)

错误示例

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台12_1765263854040__R19m.png)

3.

获取品名或者是通过品名逐级获取监管属性时，selectedPropertyValueList本身没有信息，但是请求中selectedPropertyValueList和selectedPropertyValueListJson仍要保证任意一个传递数据，value值可使用如下示例：

selected_property_value_list:[{"multi_lang_value_name":"null","multi_lang_property_name":"null","value_id":"null","value_name":"null","property_id":"null","property_name":"null"}]

selected_property_value_list_json：null

  


  


# 税务域FAQ

### 1.1. 为什么同样的税率代码,对应的下拉的监管属性可以不同

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台13_1765263939037__hYit.png)

A: 首先, 10位税号与品名监管属性的关系可以类似于树结构去理解.

这里左侧是逐渐下拉得到的最终hscode的样式, 右侧是直接输入10位税号后再自己勾选监管属性得到的样子.

其中这里的逐级下拉和10位税号检索的区别在于:

海关监管属性维护方式：

1\. 用户在“税率代码”直接录入税号，并维护税号对应所需的监管属性

2\. 用户下拉选择“品名”并根据系统推荐的监管属性项选择相应的值，系统会根据选择的监管属性值推荐税号

### 1.2. queryRegulatoryAttributesInfo方法会返回hsCode吗?

不会, 新发和编辑两种场景下都不会

### 1.3. 输入十位税号场景, 需要传递四要素吗?

queryRegulatoryAttributesInfoWithHsCode中, 四要素当前是需要传递的.

虽然总体是按照十位税号来出参, 但是四要素当前依然需要传递.

### 1.4. 查询商品税率代码入参需要传递itemId, 新发品时没有itemId怎么办?

searchProductHscodeInfo方法中, 新发品没有itemId时, 可以传递任意数字, 例如"888".

  


# 税务域调用示例

## 多语言说明

字段示例| 前端处理逻辑  
---|---  
"multiLangValueName": "Ab车轮"| 前端判断页面是否是英文  
1、非英文场景下，返回该字段,前端进行拼接；拼接格式:书籍(book)2、en_US，则该字段为空, 此时不做任何拼接  
  
  
  
  
"multiLangPropertyName": "品名",  
  
"multiLangHsCodeDesc":"对应的翻译的内容"  
"languageName":"en_US",  
| 主要是提供给ISV对propertyName字段的语言说明，默认：en_US  
  
  


### 属性名和属性值多语言示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"api": "mtop.ae.merchant.hscode.queryregulatoryattributesinfo",

"data": {

"data": {

"extendInfo": {

"hsCodeRecommendType": "fuzzy",

"source": "web"

},

"hsCode": "8518301000",

"languageName": "zh_CN",

"productNameProperty": {

"multiLangPropertyName": "品名",

"propertyId": "731",

"propertyName": "Product name",

"propertyValueList": [

{

"multiLangValueName": "耳机",

"valueId": "5054",

"valueName": "Earphones"

},

{

"multiLangValueName": "耳塞机",

"valueName": "earphones"

},

{

"multiLangValueName": "耳机",

"valueName": "headphones"

}

]

},

"propertyList": [

{

"multiLangPropertyName": "品名",

"propertyId": "731",

"propertyName": "Product name",

"propertyValueList": [

{

"multiLangValueName": "耳机",

"valueId": "5054",

"valueName": "Earphones"

},

{

"multiLangValueName": "耳塞机",

"valueName": "earphones"

},

{

"multiLangValueName": "耳机",

"valueName": "headphones"

}

]

}

],

"selectedPropertyValueList": [

  


  


]

}

},

"ret": [

"SUCCESS::调用成功"

],

"v": "1.0"

}

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片132_1765264015637__kw3j.png) ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台14_1765264043387__h2se.png)

  


hsCode描述示例

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"api": "mtop.ae.merchant.hscode.search",

"data": {

"data": [

{

"hsCode": "2801100000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Chlorine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氯"

},

{

"hsCode": "2801200000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Iodine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 碘"

},

{

"hsCode": "2801301000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Fluorine; bromine: Fluorine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氟；溴： 氟"

},

{

"hsCode": "2801302000",

"hsCodeDesc": "Fluorine, chlorine, bromine and iodine: Fluorine; bromine: Bromine",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "氟、氯、溴及碘： 氟；溴： 溴（单质）"

},

{

"hsCode": "2802000000",

"hsCodeDesc": "Sulfur, sublimed or precipitated; colloidal sulfur",

"languageName": "zh_CN",

"multiLangHsCodeDesc": "升华硫、沉淀硫及胶体硫"

}

]

},

"ret": [

"SUCCESS::调用成功"

],

"v": "1.0"

}

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_后台15_1765264077246__5tFi.png)

  


## 扩展字段说明

需要注意返回结果的扩展字段extendInfo的处理，涉及到方法如下：

1、queryRegulatoryAttributesInfo

2、selectRegulatoryAttributesOptions

  


该方法的返回结果都会包含extendInfo，例如：

"extendInfo": { "hsCodeRecommendType": "seller_input", "source": "web"}

  


在新发商品或编辑商品，需要将扩展字段的内容原封不动写入提交接口的hscode大字段中，详细可以参考

：[商品发布编辑相关接口](https://www.yuque.com/xinghui-acymr/zug5gc/rg4vg2as37c3f53b#MDHin)

## queryRegulatoryAttributesInfo方法

### 新发商品

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "6",

"categoryName": "Home Appliances",

"isLeaf": false

},

{

"categoryId": "200165142",

"categoryName": "Personal Care Appliances",

"isLeaf": false

},

{

"categoryId": "3314",

"categoryName": "Electric Shavers",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":6,\"categoryName\":\"Home Appliances\",\"isLeaf\":false},{\"categoryId\":200165142,\"categoryName\":\"Personal Care Appliances\",\"isLeaf\":false},{\"categoryId\":3314,\"categoryName\":\"Electric Shavers\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/S28a602ea548c444fac2bd0f8a4e1f6fcm.jpg",

"itemId": "1005008821903359",

"language": "zh_CN",

"scene": "new_product",

"title": "test",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 200042360,

"elementMap": {

"Brand Name": "other",

"Gender": "Male",

"Hign-concerned Chemical": "None",

"Item Type": "Electric Shaver",

"Origin": "Mainland China",

"Power Type": "Battery"

},

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "compasses",

"multiLangValueName": "指南针"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "compasses",

"multiLangValueName": "指南针"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": "zh_CN",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "fuzzy_classify",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 编辑已有商品

场景为edit_4_fields,出入参结构同上一致.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "21",

"categoryName": "Office & School Supplies",

"isLeaf": false

},

{

"categoryId": "100003155",

"categoryName": "Notebooks & Writing Pads",

"isLeaf": false

},

{

"categoryId": "200001789",

"categoryName": "Planners",

"isLeaf": true

}

],

"categoryListJson": "[ { \"categoryId\": 21, \"categoryName\": \"Office & School Supplies\", \"isLeaf\": false }, { \"categoryId\": 100003155, \"categoryName\": \"Notebooks & Writing Pads\", \"isLeaf\": false }, { \"categoryId\": 200001789, \"categoryName\": \"Planners\", \"isLeaf\": true } ]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sddaa8f989f3d4702b162dc9a2f2f29f9g.jpg",

"itemId": "1005008802410143",

"language": "zh_CN",

"scene": "edit_4_fields",

"title": "jx test cn and not cn",

"taxType": "DUTY",

"hsCode": "null",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Origin": "De(origin)"

},

"source": "ISV",

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": "zh_CN",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "ISV"

}

},

"error": null,

"errorCode": null

}

## batchQueryRegulatoryAttributesInfo方法

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"categoryList": [

{

"categoryId": "15",

"categoryName": "Home & Garden",

"isLeaf": false

},

{

"categoryId": "1541",

"categoryName": "Home Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200041145",

"categoryName": "Kitchen Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200042150",

"categoryName": "Bags & Baskets",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":15,\"categoryName\":\"Home & Garden\",\"isLeaf\":false},{\"categoryId\":1541,\"categoryName\":\"Home Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200041145,\"categoryName\":\"Kitchen Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200042150,\"categoryName\":\"Bags & Baskets\",\"isLeaf\":true}]",

"imageUrl": "https://ae01.alicdn.com/kf/Sb41220665ad947b1b49d7ae86edd57cbg.jpg",

"itemId": "1005008803312771",

"language": "zh_CN",

"scene": "new_product",

"title": "kitchen Microwave Potato Cooke Cooker Bag Baked Patata Microwave Cooking Potato Bag Microwave Oven Potato Storage bag",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 6001277093,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Material": "Non-Woven Fabric",

"Origin": "Mainland China"

},

"source": "isv",

"uniqueSeq": "test00000001",

"extendInfo": {

"title_non_english": "false"

}

},

{

"categoryList": [

{

"categoryId": "15",

"categoryName": "Home & Garden",

"isLeaf": false

},

{

"categoryId": "1541",

"categoryName": "Home Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200041145",

"categoryName": "Kitchen Storage & Organization",

"isLeaf": false

},

{

"categoryId": "200042150",

"categoryName": "Bags & Baskets",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":15,\"categoryName\":\"Home & Garden\",\"isLeaf\":false},{\"categoryId\":1541,\"categoryName\":\"Home Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200041145,\"categoryName\":\"Kitchen Storage & Organization\",\"isLeaf\":false},{\"categoryId\":200042150,\"categoryName\":\"Bags & Baskets\",\"isLeaf\":true}]",

"imageUrl": "https://ae01.alicdn.com/kf/Sb41220665ad947b1b49d7ae86edd57cbg.jpg",

"itemId": "1005008803312771",

"language": "zh_CN",

"scene": "new_product",

"title": "kitchen Microwave Potato Cooke Cooker Bag Baked Patata Microwave Cooking Potato Bag Microwave Oven Potato Storage bag",

"taxType": "DUTY",

"hsCode": null,

"sellerId": 6001277093,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Material": "Non-Woven Fabric",

"Origin": "Mainland China"

},

"source": "isv",

"uniqueSeq": "test00000002",

"extendInfo": {

"title_non_english": "false"

}

}

]

{

"success": true,

"data": [

{

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": "zh_CN",

"uniqueSeq": "test00000001",

"extendInfo": {

"source": "isv"

}

},

{

"hsCode": null,

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato bag",

"multiLangValueName": "土豆袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "cooker bag",

"multiLangValueName": "炊具袋"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "bags,baskets",

"multiLangValueName": "袋子,篮子"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "potato storage bag",

"multiLangValueName": "土豆收纳袋"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": "zh_CN",

"uniqueSeq": "test00000002",

"extendInfo": {

"source": "isv"

}

}

],

"error": null,

"errorCode": null

## searchProductHscodeInfo方法

tip:入参中的hsCode和keyWords不可同时为非空或同时为空.

### 检索hsCode

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"productId": "1005008819574071",

"keyWords": null,

"hsCode": "12",

"taxType": "DUTY",

"language": "zh_CN"

}

{

"success": true,

"data": [

{

"hsCode": "1201100000",

"hsCodeDesc": "Soybeans, whether or not broken: Seed",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 种子",

"languageName": "zh_CN"

},

{

"hsCode": "1201900005",

"hsCodeDesc": "Soybeans, whether or not broken: Other Seeds of a kind used as oil stock",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 用作油料的种子",

"languageName": "zh_CN"

},

{

"hsCode": "1201900010",

"hsCodeDesc": "Soybeans, whether or not broken: Other Other: Certified organic",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 其他:有机认证",

"languageName": "zh_CN"

},

{

"hsCode": "1201900090",

"hsCodeDesc": "Soybeans, whether or not broken: Other Other: Other",

"multiLangHsCodeDesc": "大豆,不论是否破碎: 其他 其他: 其他",

"languageName": "zh_CN"

},

{

"hsCode": "1202300500",

"hsCodeDesc": "Peanuts (ground-nuts), not roasted or otherwise cooked, whether or not shelled or broken: Seed: Described in general note 15 of the tariff schedule and entered pursuant to its provisions",

"multiLangHsCodeDesc": "花生（碎花生）,未经烘烤或以其他方式煮熟,不论是否去壳或破碎: 种子: 关税表第 15 号总注中所述,并根据其规定进入",

"languageName": "zh_CN"

}

],

"error": null,

"errorCode": null

}

### 检索文本

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"productId": "1005008389489180",

"keyWords": "吃",

"hsCode": null,

"taxType": "DUTY",

"language": "zh_CN"

}

{

"success": true,

"data": [

{

"hsCode": "6912004100",

"hsCodeDesc": "Ceramic tableware, kitchenware, other household articles and toilet articles, other than of porcelain or china: Tableware and kitchenware: Other: Other: Other: Steins with permanently attached pewter lids; candy boxes, decanters, punch bowls, pretzel dishes, tidbit dishes, tiered servers, bonbon dishes, egg cups, spoons and spoon rests, oil and vinegar sets, tumblers and salt and pepper shaker sets",

"multiLangHsCodeDesc": "陶瓷餐具、厨房用具、其他家用用品用品和盥洗用品，瓷器或瓷器除外： 其他餐具及厨房用具：其他：其他：其他：带固定锡盖的啤酒杯、糖果盒、醒酒器、酒盅、椒盐碟、小吃碟、多层点心盘、糖果盘、蛋杯、勺子及勺架、油醋瓶套装、水杯以及盐和胡椒瓶套装",

"languageName": "zh_CN"

}

],

"error": null,

"errorCode": null

}

###   


## queryRegulatoryAttributesInfoWithHsCode方法

### 编辑已有商品

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "200001075",

"categoryName": "Special Category",

"isLeaf": false

},

{

"categoryId": "200001621",

"categoryName": "Giveaways",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":200001075,\"categoryName\":\"Special Category\",\"isLeaf\":false},{\"categoryId\":200001621,\"categoryName\":\"Giveaways\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Ab38515b631714a7c981b5f9f597d4153h.png",

"itemId": "1005008814444084",

"language": "en_US",

"scene": "edit_4_fields",

"title": "11pmsleep test products202504131630 Please do not delete",

"taxType": "DUTY",

"hsCode": "2202100020",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "other",

"Origin": "AE(Origin)"

},

"source": null,

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "2202100020",

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "test products",

"multiLangValueName": "test products"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Water",

"multiLangValueName": "Water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " mineral water",

"multiLangValueName": " mineral water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " sparkling water",

"multiLangValueName": " sparkling water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " sugar-sweetened water",

"multiLangValueName": " sugar-sweetened water"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " water with sweeteners",

"multiLangValueName": " water with sweeteners"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "test products",

"multiLangValueName": "test products"

}

]

},

{

"propertyId": "759",

"propertyName": "Ingredients",

"multiLangPropertyName": "成分",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "high-intensity sweetener",

"multiLangValueName": "high-intensity sweetener"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " aspartame",

"multiLangValueName": " aspartame"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " saccharin",

"multiLangValueName": " saccharin"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "other"

}

]

},

{

"propertyId": "1004",

"propertyName": "type",

"multiLangPropertyName": "类型",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Carbonated soft drinks",

"multiLangValueName": "Carbonated soft drinks"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "other"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": null,

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "seller_input",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 新发商品

场景为new_product,出入参结构同上一致.

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "21",

"categoryName": "Office & School Supplies",

"isLeaf": false

},

{

"categoryId": "100003155",

"categoryName": "Notebooks & Writing Pads",

"isLeaf": false

},

{

"categoryId": "200001789",

"categoryName": "Planners",

"isLeaf": true

}

],

"categoryListJson": "[ { \"categoryId\": 21, \"categoryName\": \"Office & School Supplies\", \"isLeaf\": false }, { \"categoryId\": 100003155, \"categoryName\": \"Notebooks & Writing Pads\", \"isLeaf\": false }, { \"categoryId\": 200001789, \"categoryName\": \"Planners\", \"isLeaf\": true } ]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc26363bb4cd7461685020260dc3accb1h.jpg",

"itemId": "1005008551953038",

"language": "zh_CN",

"scene": "new_product",

"title": "jx test cn and not cn",

"taxType": "DUTY",

"hsCode": "2101112126",

"sellerId": 200042360,

"elementMap": {

"Brand Name": "NoEnName_Null",

"Hign-concerned Chemical": "None",

"Origin": "Mainland China"

},

"source": "ISV",

"uniqueSeq": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "2101112126",

"productNameProperty": {

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "3188",

"valueName": "Notebooks, Memo Pads",

"multiLangValueName": "手账，记事本"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

"propertyList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "品名",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "coffee",

"multiLangValueName": "咖啡"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "planners",

"multiLangValueName": "策划者"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "notebooks",

"multiLangValueName": "笔记本"

}

]

},

{

"propertyId": "759",

"propertyName": "Ingredients",

"multiLangPropertyName": "成分",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Unflavored",

"multiLangValueName": "未加香料"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "955",

"propertyName": "Processing method",

"multiLangPropertyName": "加工方式",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Uncaffeinated",

"multiLangValueName": "未脱咖啡因"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "958",

"propertyName": "Status",

"multiLangPropertyName": "状态",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Packaging for retail",

"multiLangValueName": "包装用于零售"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "1003",

"propertyName": "Kind",

"multiLangPropertyName": "种类",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "instant coffee",

"multiLangValueName": "速溶咖啡"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

},

{

"propertyId": "1004",

"propertyName": "type",

"multiLangPropertyName": "类型",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "Extracts",

"multiLangValueName": "浸膏"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " essences",

"multiLangValueName": "精华"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": " concentrates",

"multiLangValueName": "以浓缩物为基础的制剂"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": "other",

"multiLangValueName": "其他"

}

]

}

],

"selectedPropertyValueList": [

  


  


],

"languageName": null,

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "seller_input",

"source": "ISV"

}

},

"error": null,

"errorCode": null

}

## selectRegulatoryAttributesOptions方法

### 编辑已有商品

#### 逐级下拉场景

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "44",

"categoryName": "Consumer Electronics",

"isLeaf": false

},

{

"categoryId": "200003803",

"categoryName": "Smart Electronics",

"isLeaf": false

},

{

"categoryId": "200003807",

"categoryName": "Wearable Devices",

"isLeaf": false

},

{

"categoryId": "200003487",

"categoryName": "Smart Watches",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":44,\"categoryName\":\"Consumer Electronics\",\"isLeaf\":false},{\"categoryId\":200003803,\"categoryName\":\"Smart Electronics\",\"isLeaf\":false},{\"categoryId\":200003807,\"categoryName\":\"Wearable Devices\",\"isLeaf\":false},{\"categoryId\":200003487,\"categoryName\":\"Smart Watches\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc4dacb10563a4b39b3db6d432c2e875cB.jpg",

"itemId": "1005008819574049",

"language": "en_US",

"title": "123321",

"taxType": "DUTY",

"selectedPropertyValueList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": "3468",

"valueName": "Smart watch",

"multiLangValueName": "Smart watch"

},

{

"propertyId": "659",

"propertyName": "Whether Network Connectable",

"multiLangPropertyName": "Whether Network Connectable",

"valueId": "2388",

"valueName": "no",

"multiLangValueName": "no"

}

],

"selectedPropertyValueListJson": "[{\"valueId\":\"3468\",\"valueName\":\"Smart watch\",\"propertyName\":\"Product name\",\"propertyId\":\"731\",\"multiLangPropertyName\":\"Product name\",\"multiLangValueName\":\"Smart watch\"},{\"valueId\":\"2388\",\"valueName\":\"no\",\"propertyName\":\"Whether Network Connectable\",\"propertyId\":\"659\",\"multiLangPropertyName\":\"Whether Network Connectable\",\"multiLangValueName\":\"no\"}]",

"sellerId": 200042360,

"scene": "edit_4_fields",

"elementMap": {

"Activity Tracked": "other",

"Application Age Group": "kids",

"Battery Capacity": "300-450mah",

"Bluetooth-compatible Version": "3.0 and 5.1BLE dual mode",

"Brand Name": "other",

"Category": "Smart Watches",

"Compatibility": "ios",

"Function": "Shock Resistant",

"GPS": "No",

"Hign-concerned Chemical": "None",

"Language": "English",

"Mechanism": "No",

"Metrics measured": "Heart Rate Monitor",

"Multiple Dials": "Yes",

"Network Mode": "2G",

"Origin": "Hk(origin)",

"RAM": "6G",

"ROM": "128MB",

"Rear Camera": "1.3MP",

"SIM Card Available": "No",

"Screen Material": "LCD",

"Screen Shape": "SQUARE",

"System": "Android Wear",

"Type": "On Wrist",

"Voice assistant built-in": "YES",

"Waterproof Grade": "Professional Waterproof"

},

"source": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": null,

"productNameProperty": {

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": null

},

"propertyList": [

{

"propertyId": "767",

"propertyName": "Intended Use",

"multiLangPropertyName": "Intended Use",

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": [

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "1461",

"valueName": "Health Monitoring",

"multiLangValueName": "Health Monitoring"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "1019",

"valueName": "GPS Positioning",

"multiLangValueName": "GPS Positioning"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "2640",

"valueName": "Multipurpose",

"multiLangValueName": "Multipurpose"

},

{

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": "9970",

"valueName": "Other",

"multiLangValueName": "Other"

}

]

}

],

"selectedPropertyValueList": null,

"languageName": "en_US",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "web"

}

},

"error": null,

"errorCode": null

}

#### 下拉到最后层级场景

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"categoryList": [

{

"categoryId": "44",

"categoryName": "Consumer Electronics",

"isLeaf": false

},

{

"categoryId": "200003803",

"categoryName": "Smart Electronics",

"isLeaf": false

},

{

"categoryId": "200003807",

"categoryName": "Wearable Devices",

"isLeaf": false

},

{

"categoryId": "200003487",

"categoryName": "Smart Watches",

"isLeaf": true

}

],

"categoryListJson": "[{\"categoryId\":44,\"categoryName\":\"Consumer Electronics\",\"isLeaf\":false},{\"categoryId\":200003803,\"categoryName\":\"Smart Electronics\",\"isLeaf\":false},{\"categoryId\":200003807,\"categoryName\":\"Wearable Devices\",\"isLeaf\":false},{\"categoryId\":200003487,\"categoryName\":\"Smart Watches\",\"isLeaf\":true}]",

"imageUrl": "https://ae-pic-a1.aliexpress-media.com/kf/Sc4dacb10563a4b39b3db6d432c2e875cB.jpg",

"itemId": "1005008819574049",

"language": "en_US",

"title": "123321",

"taxType": "DUTY",

"selectedPropertyValueList": [

{

"propertyId": "731",

"propertyName": "Product name",

"multiLangPropertyName": "Product name",

"valueId": "3468",

"valueName": "Smart watch",

"multiLangValueName": "Smart watch"

},

{

"propertyId": "659",

"propertyName": "Whether Network Connectable",

"multiLangPropertyName": "Whether Network Connectable",

"valueId": "2388",

"valueName": "no",

"multiLangValueName": "no"

},

{

"propertyId": "767",

"propertyName": "Intended Use",

"multiLangPropertyName": "Intended Use",

"valueId": "1461",

"valueName": "Health Monitoring",

"multiLangValueName": "Health Monitoring"

}

],

"selectedPropertyValueListJson": "[{\"valueId\":\"3468\",\"valueName\":\"Smart watch\",\"propertyName\":\"Product name\",\"propertyId\":\"731\",\"multiLangPropertyName\":\"Product name\",\"multiLangValueName\":\"Smart watch\"},{\"valueId\":\"2388\",\"valueName\":\"no\",\"propertyName\":\"Whether Network Connectable\",\"propertyId\":\"659\",\"multiLangPropertyName\":\"Whether Network Connectable\",\"multiLangValueName\":\"no\"},{\"valueId\":\"1461\",\"valueName\":\"Health Monitoring\",\"propertyName\":\"Intended Use\",\"propertyId\":\"767\",\"multiLangPropertyName\":\"Intended Use\",\"multiLangValueName\":\"Health Monitoring\"}]",

"sellerId": 200042360,

"scene": "edit_4_fields",

"elementMap": {

"Activity Tracked": "other",

"Application Age Group": "kids",

"Battery Capacity": "300-450mah",

"Bluetooth-compatible Version": "3.0 and 5.1BLE dual mode",

"Brand Name": "other",

"Category": "Smart Watches",

"Compatibility": "ios",

"Function": "Shock Resistant",

"GPS": "No",

"Hign-concerned Chemical": "None",

"Language": "English",

"Mechanism": "No",

"Metrics measured": "Heart Rate Monitor",

"Multiple Dials": "Yes",

"Network Mode": "2G",

"Origin": "Hk(origin)",

"RAM": "6G",

"ROM": "128MB",

"Rear Camera": "1.3MP",

"SIM Card Available": "No",

"Screen Material": "LCD",

"Screen Shape": "SQUARE",

"System": "Android Wear",

"Type": "On Wrist",

"Voice assistant built-in": "YES",

"Waterproof Grade": "Professional Waterproof"

},

"source": null,

"extendInfo": {

"title_non_english": "false"

}

}

{

"success": true,

"data": {

"hsCode": "9031808085",

"productNameProperty": {

"propertyId": null,

"propertyName": null,

"multiLangPropertyName": null,

"valueId": null,

"valueName": null,

"multiLangValueName": null,

"propertyValueList": null

},

"propertyList": [

  


  


],

"selectedPropertyValueList": null,

"languageName": "en_US",

"uniqueSeq": null,

"extendInfo": {

"hsCodeRecommendType": "accurate",

"source": "web"

}

},

"error": null,

"errorCode": null

}

### 新发商品

# 场景为edit_4_fields,出参同上一致.
