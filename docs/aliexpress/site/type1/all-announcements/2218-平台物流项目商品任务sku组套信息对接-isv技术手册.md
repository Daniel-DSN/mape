# 【平台物流项目】商品任务+SKU组套信息对接-isv技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2218
- **Section**: All Announcements
- **docId**: 2218
- **Author**: WB607948
- **Last modified**: 2026-02-06 18:11:56
- **Views**: 4333

---

# 1、业务背景和价值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图1_1770363943510__OPr1.png)

  1. **提升商品质量：** 从商品底层信息完整度、合规性、及消费者浏览体验等视角出发，平台要求商家不断完善并校准商品基础信息，包含不仅限于商品属性、物流属性、销售属性、商品价格等纬度。
  2. **夯实商品任务体系：** 卖家工作台已上线商品任务体系，针对在线商品进行全面诊断，下发各类商品任务，要求商家及时整改完善，商家整改率表现如属性任务完成率90%以上，随业务场景的不断丰富，商家对任务心智逐渐建立。
  3. **商家多端体验一致性：** 商品任务当前仅支持卖家工作台查看及整改，90%商家在ISV操作发品无法感知商品任务，期望拉齐商家多端体验，支持在ISV侧查询及完成任务



当前已上线的商品任务类型如下：

  1. **POP &半托管 **：商品基础信息任务、合规任务、sku组套任务、件重尺任务、价格任务、物流任务、货值任务、尺码模版任务**（注：本期开放api接口针对 _物流任务_ 和 _价格任务_ 仅支持查询，不支持在ISV侧完成整改，后期会有相关新API接口开放给ISV）**
  2. **全托** ：商品基础信息任务、合规任务、sku组套任务、尺码模版任务



# 2、时间节奏

2.1、项目范围：跨境POP、半托管、全托卖家工作台涉及的全量商品任务

2.2、AE卖家工作台上线时间：已上线

2.3、ISV灰测逻辑：允许ISV自由测试

2.4、API上线时间（ISV可以正式调用的时间）：

  1. 开始时间：2026/02/05
  2. API校验时间：2026/03/12



2.5、ISV不改造对商家的具体影响：

  1. **商品任务信息：** 平台要求ISV侧在0312前完成接入，若在0312前未完成接入，暂不会影响发品；
  2. **sku组套信息：** 如未在0312前完成接入，会阻断发品。



# 3、API及改动点介绍

### **3.1API改动清单**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  获取指定类目下的子类目信息（可校验卖家权限）  
| aliexpress.category.tree.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| 出参的sku维度feature中新增字段AE_FEATURE_SKU_Multipack表示当前类目是否支持sku的组套信息，只要有这个标都算支持，value 可以不管  
**2**|  半托管商品详情查询| aliexpress.pop.choice.product.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.query&methodType=GET/POST)| 历史api，商品查询结果SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**3**|  半托管商品新发第二段提交| aliexpress.pop.choice.product.post| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST)| 历史api，半托管第二页新发参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**4**|  半托管商品编辑| aliexpress.pop.choice.product.edit| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.edit&methodType=GET/POST)| 历史api，半托管第二页编辑参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**5**|  全托管店铺-查询单个商品详情| aliexpress.choice.product.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，全托管商品查询结果SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**6**|  全托管店铺-商品发布| aliexpress.choice.product.post| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，全托管新发参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**7**|  全托管店铺-商品编辑| aliexpress.choice.product.edit| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，全托管编辑参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**8**|  商品任务类型查询| aliexpress.product.task.type.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.task.product.list)| 新接口，查询所有的任务类型  
9| 任务商品列表查询| aliexpress.product.task.product.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.task.type.query)| 新接口，分页查询商品任务列表  
  
### **3.2商品任务相关接口介绍**

#### **3.2.1商品任务相关接口列表**

aliexpress.product.task.type.query| 商品任务类型查询  
---|---  
aliexpress.product.task.product.list| 任务商品列表查询  
  
####   


#### **3.2.2接口使用方法及流程**

**第一步：调用任务类型查询接口渲染任务类型筛选项**

aliexpress.product.task.type.query

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图2_1770364043634__jSuD.png)

返回例子如下：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"task_type_list": [

{

"task_name": "商品价格任务",

"group_name": "商品价格任务",

"task_type": "PRODUCT_PRICE_DIAGNOSIS"

},

{

"task_name": "组套任务",

"group_name": "商品SKU任务",

"task_type": "SKU_CLASSIFY"

},

{

"task_name": "货值任务",

"group_name": "货值任务",

"task_type": "SKU_CARGO_PRICE"

},

{

"task_name": "物流属性任务",

"group_name": "物流属性任务",

"task_type": "SKU_SPECIAL_TYPE"

},

{

"task_name": "尺码模版任务",

"group_name": "尺码模版任务",

"task_type": "PRODUCT_SIZE_CHART_TEMPLATE"

},

{

"task_name": "商品物流任务",

"group_name": "商品物流任务",

"task_type": "PRODUCT_FREIGHT_DIAGNOSIS"

},

{

"task_name": "视频任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_VIDEO"

},

{

"task_name": "属性任务",

"group_name": "商品基础信息任务",

"task_type": "LACK_OF_REQUIRED_PROPERTY"

},

{

"task_name": "标题任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_TITLE"

},

{

"task_name": "件重尺任务",

"group_name": "商品件重尺任务",

"task_type": "SKU_PACKAGE_SIZE"

},

{

"task_name": "图片任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_PIC"

},

{

"task_name": "资质任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_QUALIFICATION"

}

],

"success": true

},

"request_id": "210*****106",

"_trace_id_": "213e******79e2edc"

}

  


第二步：调用任务商品列表接口获取当前有任务的在线商品

aliexpress.product.task.product.list

可以通过商品 ID，任务类型快速过滤搜索。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图3_1770364055220__SVGB.png)

返回例子如下：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"total": 2888,

"success": true,

"product_task": [

{

"image_url": "http://ae01.a****afa5387fE.png",

"product_id": 1005***03145,

"task_detail_list": [

{

"task_impact": "影响转化",

"task_status": 0,

"create_time": "2026-01-03 12:31:33",

"optimize_type": "POP_PUBLISH",

"expire_time": "2026-02-02 12:31:33",

"task_title": "商品基础信息任务",

"task_desc": "商品视频待上传",

"task_id": 214752567,

"task_type": "PRODUCT_VIDEO"

},

{

"task_impact": "影响转化",

"task_status": 0,

"create_time": "2025-12-31 09:06:08",

"optimize_type": "POP_PUBLISH",

"expire_time": "2026-01-30 09:06:08",

"task_title": "商品基础信息任务",

"task_desc": "商品图片待优化",

"task_id": 215556831,

"task_type": "PRODUCT_PIC"

}

],

"title": "haoyan_test_semichoice_test"

}

]

},

"request_id": "210****25",

"_trace_id_": "213ef*****9e2edc"

}

  


#### **3.2.3商品任务处理方法介绍**

  


**任务介绍**| **任务相关字段**  
---|---  
标题任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit，字段：subject_list 标题完成条件：标题大于3个单词或15个字符  
图片任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：image_u_r_ls 主图market_images 营销图完成条件：，主图大于等于5张，上传营销图  
视频任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_a_e_multimedia 商品任务，完成条件：，商品补充视频，部分类目不支持  
资质任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_qualification_struct_list 资质完成条件：补充完对应的资质  
属性任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_ae_product_propertys 商品属性，完成条件：填写完类目的所有必填属性  
sku组套任务| 调用商品编辑接口补充完对应数据后完成任务接口： 半托管：aliexpress.pop.choice.product.edit 全托管：aliexpress.choice.product.edit字段：sku_cate 组套信息完成条件：填写完组套信息  
件重尺任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：package_height、package_weight、package_width、package_length、original_box、special_product_type_list完成条件：补充完对应的件重尺信息  
价格任务| 当前仅支持查看，后续会单独提供完成接口  
物流任务| 当前仅支持查看，后续会单独提供完成接口  
货值任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：cargo_price完成条件：补充完对应的货值信息  
尺码模版任务| 调用商品编辑接口补充完对应数据后完成任务接口：POP/半托管：aliexpress.offer.product.edit全托管：aliexpress.choice.product.edit，字段：sizechart_id_list / sizechart_id完成条件：补充完对应的尺码表信息  
  
  


## 3.3 新增组套信息

### **3.3.1组套业务介绍**

  1. 组套信息商家后台已上线，本次适配API相关功能。
  2. 组套信息（sku_cate）由三部分组成，分别是分类、数量、单位。



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图4_1770364212463__pQQz.png)

### **3.3.2组套相关API列表**

aliexpress.choice.product.post| 全托管商品发布  
---|---  
aliexpress.choice.product.edit| 全托管编辑  
aliexpress.pop.choice.product.post| 半托管新发二阶段提交  
aliexpress.pop.choice.product.edit| 半托管编辑二阶段提交  
aliexpress.choice.product.query| 全托管店铺-查询单个商品详情  
aliexpress.pop.choice.product.query| 半托管商品详情查询  
aliexpress.category.tree.list| 获取指定类目下的子类目信息（可校验卖家权限）  
  
###   


### **3.3.3** 类目查询接口介绍

aliexpress.category.tree.list| 获取指定类目下的子类目信息（可校验卖家权限）  
---|---  
  
出参的sku维度feature中新增字段AE_FEATURE_SKU_Multipack表示当前类目是否支持sku的组套信息，只要有这个标都算支持，value 可以不管

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图5_1770364226414__veqS.png)

### **3.3.4组套字段（sku_cate）使用规则说明**

  1. 入参的sku维度字段新增sku_cate字段表示当前sku的组套信息数据



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图6_1770364243046__SYsG.png)

数据格式如下,需要转成json字符串提交

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{unit: '100000015', categorization: '1', num: 1}

  1. 出参的sku维度新增字段sku_cate表示当前sku的组套信息，类型为Json字符串，需要转成json对象取值



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图7_1770364255714__jVWR.png)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{unit: '100000015', categorization: '1', num: 1}

  1. **字段含义**



字段| 类型| 描述  
---|---|---  
unit| 单位| 取值见单位枚举值  
categorization| 分类类型| 取值见分类枚举值  
num| 数量| 数量 单品单件只能为1 其余必须大于1  
  
  1. **单位枚举值:**



文案| 枚举值  
---|---  
袋 (bag/bags)| 100000000  
桶 (barrel/barrels)| 100000001  
蒲式耳 (bushel/bushels)| 100000002  
箱 (carton)| 100078580  
厘米 (centimeter)| 100078581  
组合 (combo)| 101528981  
立方米 (cubic meter)| 100000003  
打 (dozen)| 100000004  
英尺 (feet)| 100078584  
加仑 (gallon)| 100000005  
克 (gram)| 100000006  
英寸 (inch)| 100078587  
千克 (kilogram)| 100000007  
千升 (kiloliter)| 100078589  
千米 (kilometer)| 100000008  
升 (liter/liters)| 100078559  
英吨 (long ton)| 100000009  
米 (meter)| 100000010  
公吨 (metric ton)| 100000011  
毫克 (milligram)| 100078560  
毫升 (milliliter)| 100078596  
毫米 (millimeter)| 100078597  
盎司 (ounce)| 100000012  
包 (pack/packs)| 100000014  
双 (pair)| 100000013  
件/个 (piece/pieces)| 100000015  
磅 (pound)| 100000016  
夸脱 (quart)| 100078603  
套 (set/sets)| 100000017  
美吨 (short ton)| 100000018  
平方英尺 (square feet)| 100078606  
平方英寸 (square inch)| 100078607  
平方米 (square meter)| 100000019  
平方码 (square yard)| 100078609  
吨 (ton)| 100000020  
码 (yard/yards)| 100078558  
  
  1. **分类的枚举值**



类型| 枚举值  
---|---  
单品单件| 1  
同款多件| 2  
混合套装| 3  
  
当选择单品单件时，那么数量只能填1，选择同款多件和混合套装时，数量必须大于1。

  1. 错误码



**错误码**| **原因**  
---|---  
CHK_CHOICE_SKU_CATEGORIZATION_NULL| **组套字段为空**  
CHK_CHOICE_SKU_CATEGORIZATION_CATE_ERROR| **类型填写错误**  
CHK_CHOICE_SKU_CATEGORIZATION_NUM_ERROR| **数量填写错误**  
CHK_CHOICE_SKU_CATEGORIZATION_UNIT_ERROR| **单位填写错误**  
  
  


**注意事项**

  1. 每个sku只允许填写一次组套信息，填写完成后不可编辑，如果编辑则接口会报错。如果必须修改则联系客服or小二手动更改



# 四、卖家工作台测试

**SKU 组套**

上述满足要求的类目可以测试，提供测试类目如下：

  


Office & School Supplies(办公、文化及教育用品)(21) > Notebooks & Writing Pads(笔记本、拍纸本等书写用品)(100003155) > Drawing Notebooks(绘画本)(200674001)

Home Improvement(家装（硬装）)(13) > Electrical Equipment & Supplies(电气设备和产品)(5) > Solar Power(太阳能设备)(200210142) > Solar Battery Chargers & Charging Kits(太阳能电池充电器)(200364145)

Beauty & Health(美容健康)(66) > Makeup(彩妆)(660103) > Makeup Brushes & Tools(化妆刷和工具)(201531503) > Makeup Brushes(化妆刷)(200001189)

  


**半托管**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图9_1770364978703__fpXA.png)

  


**全托管**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图10_1770364286609__P4Hr.png)

## **商品任务**

进入商品管理页即可测试

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图11_1770364294810__dQND.png)

---

## 中文原文

# 1、业务背景和价值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图1_1770363943510__OPr1.png)

  1. **提升商品质量：** 从商品底层信息完整度、合规性、及消费者浏览体验等视角出发，平台要求商家不断完善并校准商品基础信息，包含不仅限于商品属性、物流属性、销售属性、商品价格等纬度。
  2. **夯实商品任务体系：** 卖家工作台已上线商品任务体系，针对在线商品进行全面诊断，下发各类商品任务，要求商家及时整改完善，商家整改率表现如属性任务完成率90%以上，随业务场景的不断丰富，商家对任务心智逐渐建立。
  3. **商家多端体验一致性：** 商品任务当前仅支持卖家工作台查看及整改，90%商家在ISV操作发品无法感知商品任务，期望拉齐商家多端体验，支持在ISV侧查询及完成任务



当前已上线的商品任务类型如下：

  1. **POP &半托管 **：商品基础信息任务、合规任务、sku组套任务、件重尺任务、价格任务、物流任务、货值任务、尺码模版任务**（注：本期开放api接口针对 _物流任务_ 和 _价格任务_ 仅支持查询，不支持在ISV侧完成整改，后期会有相关新API接口开放给ISV）**
  2. **全托** ：商品基础信息任务、合规任务、sku组套任务、尺码模版任务



# 2、时间节奏

2.1、项目范围：跨境POP、半托管、全托卖家工作台涉及的全量商品任务

2.2、AE卖家工作台上线时间：已上线

2.3、ISV灰测逻辑：允许ISV自由测试

2.4、API上线时间（ISV可以正式调用的时间）：

  1. 开始时间：2026/02/05
  2. API校验时间：2026/03/12



2.5、ISV不改造对商家的具体影响：

  1. **商品任务信息：** 平台要求ISV侧在0312前完成接入，若在0312前未完成接入，暂不会影响发品；
  2. **sku组套信息：** 如未在0312前完成接入，会阻断发品。



# 3、API及改动点介绍

### **3.1API改动清单**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  获取指定类目下的子类目信息（可校验卖家权限）  
| aliexpress.category.tree.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| 出参的sku维度feature中新增字段AE_FEATURE_SKU_Multipack表示当前类目是否支持sku的组套信息，只要有这个标都算支持，value 可以不管  
**2**|  半托管商品详情查询| aliexpress.pop.choice.product.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.query&methodType=GET/POST)| 历史api，商品查询结果SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**3**|  半托管商品新发第二段提交| aliexpress.pop.choice.product.post| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST)| 历史api，半托管第二页新发参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**4**|  半托管商品编辑| aliexpress.pop.choice.product.edit| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.edit&methodType=GET/POST)| 历史api，半托管第二页编辑参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**5**|  全托管店铺-查询单个商品详情| aliexpress.choice.product.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，全托管商品查询结果SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**6**|  全托管店铺-商品发布| aliexpress.choice.product.post| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，全托管新发参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**7**|  全托管店铺-商品编辑| aliexpress.choice.product.edit| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，全托管编辑参数SKU维度里面新增字段sku_cate，表示当前sku的组套信息。  
**8**|  商品任务类型查询| aliexpress.product.task.type.query| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.task.product.list)| 新接口，查询所有的任务类型  
9| 任务商品列表查询| aliexpress.product.task.product.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21463&path=aliexpress.product.task.type.query)| 新接口，分页查询商品任务列表  
  
### **3.2商品任务相关接口介绍**

#### **3.2.1商品任务相关接口列表**

aliexpress.product.task.type.query| 商品任务类型查询  
---|---  
aliexpress.product.task.product.list| 任务商品列表查询  
  
####   


#### **3.2.2接口使用方法及流程**

**第一步：调用任务类型查询接口渲染任务类型筛选项**

aliexpress.product.task.type.query

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图2_1770364043634__jSuD.png)

返回例子如下：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"task_type_list": [

{

"task_name": "商品价格任务",

"group_name": "商品价格任务",

"task_type": "PRODUCT_PRICE_DIAGNOSIS"

},

{

"task_name": "组套任务",

"group_name": "商品SKU任务",

"task_type": "SKU_CLASSIFY"

},

{

"task_name": "货值任务",

"group_name": "货值任务",

"task_type": "SKU_CARGO_PRICE"

},

{

"task_name": "物流属性任务",

"group_name": "物流属性任务",

"task_type": "SKU_SPECIAL_TYPE"

},

{

"task_name": "尺码模版任务",

"group_name": "尺码模版任务",

"task_type": "PRODUCT_SIZE_CHART_TEMPLATE"

},

{

"task_name": "商品物流任务",

"group_name": "商品物流任务",

"task_type": "PRODUCT_FREIGHT_DIAGNOSIS"

},

{

"task_name": "视频任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_VIDEO"

},

{

"task_name": "属性任务",

"group_name": "商品基础信息任务",

"task_type": "LACK_OF_REQUIRED_PROPERTY"

},

{

"task_name": "标题任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_TITLE"

},

{

"task_name": "件重尺任务",

"group_name": "商品件重尺任务",

"task_type": "SKU_PACKAGE_SIZE"

},

{

"task_name": "图片任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_PIC"

},

{

"task_name": "资质任务",

"group_name": "商品基础信息任务",

"task_type": "PRODUCT_QUALIFICATION"

}

],

"success": true

},

"request_id": "210*****106",

"_trace_id_": "213e******79e2edc"

}

  


第二步：调用任务商品列表接口获取当前有任务的在线商品

aliexpress.product.task.product.list

可以通过商品 ID，任务类型快速过滤搜索。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图3_1770364055220__SVGB.png)

返回例子如下：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"result": {

"total": 2888,

"success": true,

"product_task": [

{

"image_url": "http://ae01.a****afa5387fE.png",

"product_id": 1005***03145,

"task_detail_list": [

{

"task_impact": "影响转化",

"task_status": 0,

"create_time": "2026-01-03 12:31:33",

"optimize_type": "POP_PUBLISH",

"expire_time": "2026-02-02 12:31:33",

"task_title": "商品基础信息任务",

"task_desc": "商品视频待上传",

"task_id": 214752567,

"task_type": "PRODUCT_VIDEO"

},

{

"task_impact": "影响转化",

"task_status": 0,

"create_time": "2025-12-31 09:06:08",

"optimize_type": "POP_PUBLISH",

"expire_time": "2026-01-30 09:06:08",

"task_title": "商品基础信息任务",

"task_desc": "商品图片待优化",

"task_id": 215556831,

"task_type": "PRODUCT_PIC"

}

],

"title": "haoyan_test_semichoice_test"

}

]

},

"request_id": "210****25",

"_trace_id_": "213ef*****9e2edc"

}

  


#### **3.2.3商品任务处理方法介绍**

  


**任务介绍**| **任务相关字段**  
---|---  
标题任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit，字段：subject_list 标题完成条件：标题大于3个单词或15个字符  
图片任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：image_u_r_ls 主图market_images 营销图完成条件：，主图大于等于5张，上传营销图  
视频任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_a_e_multimedia 商品任务，完成条件：，商品补充视频，部分类目不支持  
资质任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_qualification_struct_list 资质完成条件：补充完对应的资质  
属性任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：aeop_ae_product_propertys 商品属性，完成条件：填写完类目的所有必填属性  
sku组套任务| 调用商品编辑接口补充完对应数据后完成任务接口：半托管：aliexpress.pop.choice.product.edit全托管：aliexpress.choice.product.edit字段：sku_cate 组套信息完成条件：填写完组套信息  
件重尺任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：package_height、package_weight、package_width、package_length、original_box、special_product_type_list完成条件：补充完对应的件重尺信息  
价格任务| 当前仅支持查看，后续会单独提供完成接口  
物流任务| 当前仅支持查看，后续会单独提供完成接口  
货值任务| 调用商品编辑接口补充完对应数据后完成任务接口：aliexpress.offer.product.edit字段：cargo_price完成条件：补充完对应的货值信息  
尺码模版任务| 调用商品编辑接口补充完对应数据后完成任务接口：POP/半托管：aliexpress.offer.product.edit全托管：aliexpress.choice.product.edit，字段：sizechart_id_list / sizechart_id完成条件：补充完对应的尺码表信息  
  
  


## 3.3 新增组套信息

### **3.3.1组套业务介绍**

  1. 组套信息商家后台已上线，本次适配API相关功能。
  2. 组套信息（sku_cate）由三部分组成，分别是分类、数量、单位。



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图4_1770364212463__pQQz.png)

### **3.3.2组套相关API列表**

aliexpress.choice.product.post| 全托管商品发布  
---|---  
aliexpress.choice.product.edit| 全托管编辑  
aliexpress.pop.choice.product.post| 半托管新发二阶段提交  
aliexpress.pop.choice.product.edit| 半托管编辑二阶段提交  
aliexpress.choice.product.query| 全托管店铺-查询单个商品详情  
aliexpress.pop.choice.product.query| 半托管商品详情查询  
aliexpress.category.tree.list| 获取指定类目下的子类目信息（可校验卖家权限）  
  
###   


### **3.3.3** 类目查询接口介绍

aliexpress.category.tree.list| 获取指定类目下的子类目信息（可校验卖家权限）  
---|---  
  
出参的sku维度feature中新增字段AE_FEATURE_SKU_Multipack表示当前类目是否支持sku的组套信息，只要有这个标都算支持，value 可以不管

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图5_1770364226414__veqS.png)

### **3.3.4组套字段（sku_cate）使用规则说明**

  1. 入参的sku维度字段新增sku_cate字段表示当前sku的组套信息数据



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图6_1770364243046__SYsG.png)

数据格式如下,需要转成json字符串提交

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{unit: '100000015', categorization: '1', num: 1}

  1. 出参的sku维度新增字段sku_cate表示当前sku的组套信息，类型为Json字符串，需要转成json对象取值



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图7_1770364255714__jVWR.png)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{unit: '100000015', categorization: '1', num: 1}

  1. **字段含义**



**字段**| **类型**| **描述**  
---|---|---  
unit| 单位| 取值见单位枚举值  
categorization| 分类类型| 取值见分类枚举值  
num| 数量| 数量单品单件只能为1其余必须大于1  
  
  1. **单位枚举值:**



**文案**| **枚举值**  
---|---  
袋 (bag/bags)| 100000000  
桶 (barrel/barrels)| 100000001  
蒲式耳 (bushel/bushels)| 100000002  
箱 (carton)| 100078580  
厘米 (centimeter)| 100078581  
组合 (combo)| 101528981  
立方米 (cubic meter)| 100000003  
打 (dozen)| 100000004  
英尺 (feet)| 100078584  
加仑 (gallon)| 100000005  
克 (gram)| 100000006  
英寸 (inch)| 100078587  
千克 (kilogram)| 100000007  
千升 (kiloliter)| 100078589  
千米 (kilometer)| 100000008  
升 (liter/liters)| 100078559  
英吨 (long ton)| 100000009  
米 (meter)| 100000010  
公吨 (metric ton)| 100000011  
毫克 (milligram)| 100078560  
毫升 (milliliter)| 100078596  
毫米 (millimeter)| 100078597  
盎司 (ounce)| 100000012  
包 (pack/packs)| 100000014  
双 (pair)| 100000013  
件/个 (piece/pieces)| 100000015  
磅 (pound)| 100000016  
夸脱 (quart)| 100078603  
套 (set/sets)| 100000017  
美吨 (short ton)| 100000018  
平方英尺 (square feet)| 100078606  
平方英寸 (square inch)| 100078607  
平方米 (square meter)| 100000019  
平方码 (square yard)| 100078609  
吨 (ton)| 100000020  
码 (yard/yards)| 100078558  
  
  1. **分类的枚举值**



**类型**| **枚举值**  
---|---  
单品单件| 1  
同款多件| 2  
混合套装| 3  
  
当选择单品单件时，那么数量只能填1，选择同款多件和混合套装时，数量必须大于1。

  1. 错误码



**错误码**| **原因**  
---|---  
CHK_CHOICE_SKU_CATEGORIZATION_NULL| 组套字段为空  
CHK_CHOICE_SKU_CATEGORIZATION_CATE_ERROR| 类型填写错误  
CHK_CHOICE_SKU_CATEGORIZATION_NUM_ERROR| 数量填写错误  
CHK_CHOICE_SKU_CATEGORIZATION_UNIT_ERROR| 单位填写错误  
  
  


**注意事项**

  1. 每个sku只允许填写一次组套信息，填写完成后不可编辑，如果编辑则接口会报错。如果必须修改则联系客服or小二手动更改



# 四、卖家工作台测试

**SKU 组套**

上述满足要求的类目可以测试，提供测试类目如下：

Office & School Supplies(办公、文化及教育用品)(21) > Notebooks & Writing Pads(笔记本、拍纸本等书写用品)(100003155) > Drawing Notebooks(绘画本)(200674001)

  


Home Improvement(家装（硬装）)(13) > Electrical Equipment & Supplies(电气设备和产品)(5) > Solar Power(太阳能设备)(200210142) > Solar Battery Chargers & Charging Kits(太阳能电池充电器)(200364145)

  


Beauty & Health(美容健康)(66) > Makeup(彩妆)(660103) > Makeup Brushes & Tools(化妆刷和工具)(201531503) > Makeup Brushes(化妆刷)(200001189)

  


**半托管**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图9_1770364978703__fpXA.png)

  


**全托管**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图10_1770364286609__P4Hr.png)

## **商品任务**

进入商品管理页即可测试

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图11_1770364294810__dQND.png)
