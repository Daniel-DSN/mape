# POP-定制品2期-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1977
- **Section**: All Announcements
- **docId**: 1977
- **Author**: WB607948
- **Last modified**: 2025-10-22 11:09:37
- **Views**: 4363

---

# 1、业务背景和价值 

定制产品1.0和2.0已经于2024-7月/2025-1月分别上线，已经实现定制品标签能力建设，并完成供应链、商家侧、用户侧、服务履约的全链路基础建设。

  


为实现进一步提升商家效率、优化用户体验的需求，2025-9月速卖通针对定制产品全链路实现了新升级；商家构建定制系统（商家设计、页面搭建、用户定制）；** _图层化设计 &可视化搭建_**的方式打通商家和用户，商家用户所见即所得；商家可借助AI模版完成设计模版和功能模版的** _SKU批量集成铺货_** ；可快速迭代丰富组件，拓宽定制垂直品类；

  


**定制产品1.0 &2.0api接口已经与2025-2月对ISV伙伴开放使用，****现阶段需补充新增3.0接口，保障商家更高效处理定制商品，提升使用效率；**

  


#  2、时间节奏

2.1**、项目范围：** POP跨境非仓发商家

2.2、**卖家工作台上线时间：**

**2025/09/02上线 _（现阶段灰测5000家商家）_ 、预计2025/09/30前完成全量商家覆盖**

**<https://rule.aliexpress.com/rule-channels/36963666/174954990>**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1758510409050__c1XW.png)

2.3、ISV灰测逻辑：**灰测逻辑很重要，任何信息GAP都会导致极大影响** ，

  1. 常规：允许ISV自由测试，ISV可以选择对接或者不对接
  2. 复杂：允许ISV自由测试，平台限定某个时间节点ISV必须完成改造（一般是API上线后的第30天），否则到期就报错或者功能阻断
  3. 极端：针对某个逻辑或者值调整后卖家工作台和API同时生效的项目，ISV需要提供愿意配合的真实商家cnid给到平台技术进行加白，加白后才能进行功能测试



2.4、**API上线时间（ISV可以正式调用的时间）：****2025/09/09**

2.5、**其他注意事项，如有请补充：****新增API接口需与原有定制品接口同时保留、商家迁移期3-6个月后下线原有老定制品接口**

#  3、API及改动点

## 3.1 业务流程图

## ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1758510518927__8R1A.png)

## 3.2 卖家工作台DEMO

[【个性化定制】速卖通定制模板搭建教程- POP跨境](https://www.yuque.com/tianqing-dl2ii/rhop4q/asi2zhz14d7v551r?singleDoc#)

**卖家侧-可通过设计模板搭建实现批量关联商品、商家端前端定制商品效果预览 _（点击展开）_**

  1. 设计模板



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1758510532128__GPn6.png)

  1. 定制搭建能力（组件模块）



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1758510546160__i9sz.png)

  1. 定制关联



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1758510564826__AOo2.png)

## 3.3 API介绍

### 开放API使用步骤

  1. 商家在**AE卖家中心-商品管理-定制商品-管理定制搭建-新建定制设计模板** 进行创建定制设计模板、完成后保存。因为定制设计模板的交互较复杂，开发平台不提供保存接口，仅提供列表查询、详情查询。
  2. 创建或修改定制搭建模板，定制搭建模板中需关联定制设计模板，用于替换图层、文案等元素。开放平台提供列表查询、详情查询、配置项查询、保存、删除接口。
  3. 给商品绑定定制搭建模板，绑定后经审核通过即生效，如果绑定后再次修改定制搭建模板，则商品需要重新送审。开放平台提供绑定接口。



PS：API使用逻辑可参照上述速卖通定制模板搭建教程，定制流程比较复杂，建议前后端开发同学在AE平台上体验一遍创建设计模板、创建定制模板、商品绑定模板的全流程，以便更好理解定制逻辑。

注意：多个接口入参中涉及填写商家侧的图片url，上传图片请使用开放平台提供的工具方法：`aliexpress.photobank.redefining.uploadimageforsdk`。

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 提交商品定制信息新(支持关联定制模版)| aliexpress.customize.template.product.submit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.template.product.submit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.template.product.submit&methodType=GET/POST)| 新定制商品提交接口，采用定制模版来升级标准定制商品用此接口。  
2| 查询单个商品定制信息| aliexpress.customize.product.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.detail&methodType=GET/POST)| 已有接口，出参新增定制模版主模版id和子模版id字段。  
3| 提交商品定制信息| aliexpress.customize.product.submit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.submit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.submit&methodType=GET/POST)| 旧定制商品提交接口，无改造， 内部新增校验逻辑。  
4| 查询定制商品可定制商品/已定制商品列表| aliexpress.customize.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.query&methodType=GET/POST)| 旧接口，查询可定制/已定制商品列表，无改造  
5| 查询新版定制设计模板列表| aliexpress.product.customize.design.template.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST)| 新增接口  
6| 查询新版设计模板内容| aliexpress.product.customize.design.template.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST)| 新增接口  
7| 查询新版定制模板列表| aliexpress.product.customize.template.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST)| 新增接口  
8| 查询新版定制模板详情| aliexpress.product.customize.template.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST)| 新增接口  
9| 保存新版定制模板| aliexpress.product.customize.template.save| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST)| 新增接口  
10| 删除新版定制模板| aliexpress.product.customize.template.delete| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST)| 新增接口  
11| 查询新版定制配置项| aliexpress.product.customize.template.config| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST)| 新增接口  
12| 查询定制商品订单关联的用户定制数据| aliexpress.product.customize.data.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET)| 接口已兼容了新老定制模板下的用户定制数据。若商家仍使用老定制模板，不需感知本次更新；若商家使用了新定制模板，需消费新模板字段，详细说明见下文。  
13| 查询交易订单详情| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 历史接口，支持查询交易订单上定制信息  
14| 查询交易订单列表| aliexpress.trade.seller.orderlist.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)| 历史接口，支持查询交易订单上定制信息  
  
### 定制域

#### 3.3.1 查询新版定制设计模板列表

**API：** aliexpress.product.customize.design.template.list

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST)

查询时可选填out_biz_id、search_key。out_biz_id一般不需要感知，在创建设计模板后生成。search_key是商家填的模板名称，如果有诉求可以按模板名称进行查询。id是设计模板的唯一键，在【查询新版设计模板内容】的接口把此id填入template_id。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1758510589989__hqqU.png)

#### 3.3.2 查询新版设计模板内容

**API：** aliexpress.product.customize.design.template.detail

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST)

根据【查询新版定制设计模板列表】接口查出的id填到template_id，查询该设计模板的内容。need_content根据需要填true/false。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_设计模版内容_1758510790404__FR1O.png)

#### 3.3.3 查询新版定制模板列表

**API：** aliexpress.product.customize.template.list

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST)

search_key选填，是定制搭建模板的名称，可按名称搜索。返回的main_id是该定制搭建模板不变的ID，用于商品绑定模板。sub_id是该定制搭建模板当前版本的ID，每次更新该定制搭建模板将生成新的sub_id。【查询新版定制模板详情】中把main_id传过去。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询新版定制模版列表_1758510892966__ox0g.png)

#### 3.3.4 查询新版定制模板详情

**API：** aliexpress.product.customize.template.detail

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST)

定制项类型。preview： 预览组件； text：文本组件； image-upload：图片上传组件； select-text： 单选组件-文本；select-font： 单选组件-字体； select-color： 单选组件-颜色； select-image： 单选组件-图片

不同定制项类型的attributes不同。

  1. image-upload：{"cutOut":true,"aiMaterial":true,"backgroundRemoval":true}。
  2. text：{"maxLength":40}



不同定制项类型的options的value不同。

  1. select-text： "{\"text\":\"值\"}"
  2. select-font： "{\"fontFamily\":\"Airfool\",\"fontId\":\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\",\"name\":\"Airfool\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\"}" 
  3. select-color： "{\"color\":\"#e97878\"}" 
  4. select-image："{\"name\":\"511R08A1761X3389_E01.JPEG\",\"src\":\"https://ae01.alicdn.com/kf/Sd25a7690f6b045ff9445f59f4faf614ar.jpeg\",\"width\":1125,\"height\":1125}"



image-upload有children，用于绑定多个模板图层。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询定制模版详情_1758510941478__wuoP.png)

#### 3.3.5 保存新版定制模板

**API：** aliexpress.product.customize.template.save

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST)

定制项类型。preview： 预览组件； text：文本组件； image-upload：图片上传组件； select-text： 单选组件-文本；select-font： 单选组件-字体； select-color： 单选组件-颜色； select-image： 单选组件-图片

不同定制项类型的attributes不同。

  1. image-upload：{"cutOut":true,"aiMaterial":true,"backgroundRemoval":true}。
  2. text：{"maxLength":40}



不同定制项类型的options的value不同。

  1. select-text： "{\"text\":\"值\"}"
  2. select-font： "{\"fontFamily\":\"Airfool\",\"fontId\":\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\",\"name\":\"Airfool\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\"}" 
  3. select-color： "{\"color\":\"#e97878\"}" 
  4. select-image："{\"name\":\"511R08A1761X3389_E01.JPEG\",\"src\":\"https://ae01.alicdn.com/kf/Sd25a7690f6b045ff9445f59f4faf614ar.jpeg\",\"width\":1125,\"height\":1125}"



image-upload有children，用于绑定多个模板图层。

如果是第一次创建保存，没有main_id不用传，如果是更新，要传main_id。

入参中的components是定制组件，不用填，接口中用做结构示意，实际请求时把components转JSONString填到content。

**校验逻辑：**

**1.最多10个组件（** components.size<=10**）**

**2.image-upload、select-text、select-font、select-color、select-image：一个组件最多20个选项、选项不重复。**

**3.image-upload：每个选项必须来自同一设计模板、每个选项必须来自不同图层**

**4.多个select-text/text的图层不重复**

**5.多个select-color的图层不重复**

**6.多个select-font的图层不重复**

**7.多个preview的图层不重复**

**8.多个select-image的图层不重复**

**9.image-upload、select-image、preview必须关联设计元素**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_保存定制模版_1758510985034__230K.png)

  


####  3.3.6 删除新版定制模板

**API：** aliexpress.product.customize.template.delete

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST)

根据main_id删除定制模板

  


#### 3.3.7 查询新版定制配置项

**API：** aliexpress.product.customize.template.config

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST)

目前仅支持查询字体，"biz_key":"customize-font"

#### 3.3.8 查询定制商品订单关联的用户定制数据

**API：** aliexpress.product.customize.data.query

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET)

接口已兼容了新老定制模板下的用户定制数据。若商家仍使用老定制模板，不需感知本次更新；若商家使用了新定制模板，需消费新模板字段（下图红框内字段）。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1758511084267__BfPf.png)

customize_template_tag是模板类型，本次新定制的模板类型是TEMPLATE，其余是老定制。

customize_items_json是components+用户填的信息结合得到的对象转string。比起components字段多了**value和extValue，** 是用户填的数据。比如

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_21_1758511185649__JdQs.png)

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_22_1758511199988__qkaM.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_23_1758511212014__Osds.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_24_1758511249691__Cu4Q.png)

完整的customize_items_json例子：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{\"components\":[{\"id\":\"633185c3-fbe7-478a-8022-bd7fbde73347\",\"name\":\"Preview test 1\",\"outBizId\":\"jj9EhTRTZN\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2e6ec00c40d249c59ab8164bae9202199.png\",\"templateId\":\"10000054004360\",\"templateName\":\"未命名未名城\",\"type\":\"preview\"},{\"id\":\"035a1532-8529-45d5-a422-d313a5c0850e\",\"name\":\"Downloading options - over 20 text\",\"options\":[{\"id\":\"eb0708ac-56ad-450f-bc6c-7bcd60763bee\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 1\\\\\"}\"},{\"id\":\"2005205e-2bd0-4aa5-bf13-ee8323000e13\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 2\\\\\"}\"},{\"id\":\"7a397e71-d91e-4054-ab72-469186973910\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 3\\\\\"}\"},{\"id\":\"cad5b342-609d-4354-a92e-82583ac50dbd\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 4\\\\\"}\"},{\"id\":\"c490bbae-548c-4189-b970-680906f2f151\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 5\\\\\"}\"},{\"id\":\"d5cb09de-41e4-4968-8400-132cca26dd5f\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 6\\\\\"}\"},{\"id\":\"b6f15450-de47-4849-95ee-84bb7fc6df17\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 7\\\\\"}\"},{\"id\":\"a4b28c9c-a269-4767-9f60-8a91c7423230\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 8\\\\\"}\"},{\"id\":\"2766be30-d80e-4f92-b96c-18c72f694011\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 9\\\\\"}\"},{\"id\":\"9e084cd8-b8f6-4348-90bf-60f4e849980c\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 10\\\\\"}\"},{\"id\":\"c4ce11f4-2804-4012-98bb-3ed2d12a7871\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 11\\\\\"}\"},{\"id\":\"0bda6ed5-34f4-4cec-a4a7-f961bce67a67\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 12\\\\\"}\"},{\"id\":\"0f808c58-be01-4a4d-9f1e-6619182b04e6\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 13\\\\\"}\"},{\"id\":\"4f3c22d4-8619-468f-a115-a444b5beb128\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 14\\\\\"}\"},{\"id\":\"64a9b96e-39ed-4ad6-94a9-8d8656391e38\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 15\\\\\"}\"},{\"id\":\"c23e1719-d458-42a7-b569-45c6c78c5475\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 16\\\\\"}\"},{\"id\":\"727efc0a-11e7-4709-bf0d-a6f07336ab9a\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 17\\\\\"}\"},{\"id\":\"c8d2cd6b-ce36-4431-93b5-4ea47542a7f8\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 18\\\\\"}\"},{\"id\":\"2a79ad0a-5001-4ecf-ac65-4e14927159d4\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 19\\\\\"}\"},{\"id\":\"d4b8f234-94d0-48a6-ad5b-495302b7352c\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test20\\\\\"}\"}],\"remark\":\"Download text for more than 20\",\"type\":\"select-text\",\"value\":\"Test 1\",\"extValue\":{\"text\":\"Test 1\"}},{\"id\":\"06d97900-b653-4bf1-b36b-00b3b9e49365\",\"name\":\"Downloading options - 20 fonts over\",\"options\":[{\"id\":\"0da5f204-ff4e-412d-8e8d-2795683198e4\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"3dbe6ff6-b1cd-495b-ace4-799f4a8e6a50\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"ac5d5048-9867-416c-b3c0-45f1cfeb9837\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Airfool\\\\\",\\\\\"fontId\\\\\":\\\\\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\\\\\",\\\\\"name\\\\\":\\\\\"Airfool\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\\\\\"}\"},{\"id\":\"cbb26190-179a-43c2-a9e3-93dc03950127\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bagnard Sans Regular\\\\\",\\\\\"fontId\\\\\":\\\\\"973714d3-a5a9-4f15-9faa-49813f5ad524\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S78b9a1d4ee1145178646a49fda0b39f96.otf\\\\\",\\\\\"name\\\\\":\\\\\"BagnardSans\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sce58b744825b4b0b8b1e9b8e5bcbee1cw.svg\\\\\"}\"},{\"id\":\"220d63a9-d654-41d7-a1c3-829a9532d6bc\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bahiana\\\\\",\\\\\"fontId\\\\\":\\\\\"e33cd616-52e2-4a39-b510-3ac42e2931dd\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa2e065cf84fc44379c7efd5cad6de2730.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Bahiana-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S799eebceccb24bdcb073664740e0ceedj.svg\\\\\"}\"},{\"id\":\"ba0b4298-35e1-48f8-8592-81be4f645e98\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Black Han Sans\\\\\",\\\\\"fontId\\\\\":\\\\\"480ecb41-db3e-48bb-8d65-a79167f99716\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S675fa82bd0a14c9aac5810ebaa89ae6bI.ttf\\\\\",\\\\\"name\\\\\":\\\\\"BlackHanSans-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S9413412fa9e4456e9d056ba7ce6eace7I.svg\\\\\"}\"},{\"id\":\"76a2262b-af71-47ff-a64a-e26f06855138\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Career\\\\\",\\\\\"fontId\\\\\":\\\\\"58b48752-f2e0-4839-8e44-9c4212cd3fc2\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S8633c86839c348c4b98ff776e81456a3Z.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Career\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Medium\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Scc48863afa2e4844a6cac4d1e046b49cZ.svg\\\\\"}\"},{\"id\":\"42aad9b6-665a-4231-86dc-9622edae33fc\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"CorporateURWReg\\\\\",\\\\\"fontId\\\\\":\\\\\"2d1cee72-f875-4b41-a338-178c7cf944d8\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S43fed3abc1ae4fe9b5987d5dfdc69a2ae.otf\\\\\",\\\\\"name\\\\\":\\\\\"CorporateURW-Reg\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2a57db226a8045e88a99a6792e66bebco.svg\\\\\"}\"},{\"id\":\"da9f60d2-cf35-4ac3-aa91-f224a0c47faf\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Creepster\\\\\",\\\\\"fontId\\\\\":\\\\\"286427ee-4023-4932-9366-6bfda8403cec\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa180e91533554b399fa9588bf9cebb3dr.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Creepster-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S86b7165a6a464d9b871045671b3a5080z.svg\\\\\"}\"},{\"id\":\"9abc7a65-269f-4fa7-9290-2ceef6d608ba\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Cute Aurora\\\\\",\\\\\"fontId\\\\\":\\\\\"c75a3717-3d47-4316-b0ad-aea4214de3cf\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S784ae937c1714b7b93ebab859983f643i.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Cute_Aurora_demo\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S9f84ca84de6d4943a5779b8b8274b0fe6.svg\\\\\"}\"},{\"id\":\"916c7ce5-7273-4b5e-8136-6f1503b01925\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"DIN OT\\\\\",\\\\\"fontId\\\\\":\\\\\"fe415074-bec9-4f33-9612-14bd6f436aa9\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S145fcd5f7c6a4dae9399baa8c3f8aa77C.otf\\\\\",\\\\\"name\\\\\":\\\\\"DINOT-Bold\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Bold\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2129bb9b8e4f4bf7984a0092e91b6941T.svg\\\\\"}\"},{\"id\":\"80f3bb2a-fe2e-4b0f-8a1e-0342e549b109\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Dancing Script\\\\\",\\\\\"fontId\\\\\":\\\\\"4b5019db-9b72-40a4-9992-966cc35c8719\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sf2daf08f6eb64b9f94716fb733813cffi.ttf\\\\\",\\\\\"name\\\\\":\\\\\"DancingScript-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Se51a3333a5e3405b8560f950b2587b2aY.svg\\\\\"}\"},{\"id\":\"8e85ff51-c3d5-4ee0-b908-466910e7e3ec\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"806c03f2-9ef0-4a46-9e42-8ff1796a398d\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"9f1c8856-d72e-45fc-a0ec-307b4d200d67\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bagnard Sans Regular\\\\\",\\\\\"fontId\\\\\":\\\\\"973714d3-a5a9-4f15-9faa-49813f5ad524\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S78b9a1d4ee1145178646a49fda0b39f96.otf\\\\\",\\\\\"name\\\\\":\\\\\"BagnardSans\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sce58b744825b4b0b8b1e9b8e5bcbee1cw.svg\\\\\"}\"},{\"id\":\"135b9f07-b758-434f-ac99-dddc2f196737\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bahiana\\\\\",\\\\\"fontId\\\\\":\\\\\"e33cd616-52e2-4a39-b510-3ac42e2931dd\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa2e065cf84fc44379c7efd5cad6de2730.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Bahiana-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S799eebceccb24bdcb073664740e0ceedj.svg\\\\\"}\"},{\"id\":\"9009302e-75b1-4c04-97c0-bcc9122ea0b0\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Nobile\\\\\",\\\\\"fontId\\\\\":\\\\\"66c6c2f8-5213-4197-95f4-7267cd09951b\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S3b72480829b144f2a7932570553c27ecA.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Nobile-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S8490c62cbbc84586b48620bbdd0e052eI.svg\\\\\"}\"},{\"id\":\"93b20c56-d029-4d81-97f9-951c67251b63\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Roboto Black\\\\\",\\\\\"fontId\\\\\":\\\\\"6d9d8825-09ed-4c75-9b09-8e5a83f48c04\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sb6d2c273b57d44f2ac2610d80c71868cz.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Roboto-BlackItalic\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Italic\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S569eb2ec85124d49a157ec4e0008c1f4m.svg\\\\\"}\"},{\"id\":\"655e5ad6-e454-4a65-b068-f087ebbc3679\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Krisha\\\\\",\\\\\"fontId\\\\\":\\\\\"da2092ac-e4b9-4fc5-8c1e-fd0ecbfbfa1f\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S5dd0be9046024a18bfdfc9d5b4714fa3N.otf\\\\\",\\\\\"name\\\\\":\\\\\"Krisha-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S5acf5720426f4118948a2b16fe49236eF.svg\\\\\"}\"},{\"id\":\"69ae62ad-633a-4660-929a-ff0a57ba4b48\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Oswald\\\\\",\\\\\"fontId\\\\\":\\\\\"1a084076-fc87-4a1d-9752-c8daef7a4a40\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sb114425053a64d709b50c72683dcf3b36.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Oswald-Bold\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Bold\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S537e2074c13248fdbfecabb0cb7ebd87l.svg\\\\\"}\"}],\"remark\":\"Download the fonts over 20\",\"type\":\"select-font\",\"value\":\"Adamina-Regular\",\"extValue\":{\"fontFamily\":\"Adamina\",\"fontId\":\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\",\"name\":\"Adamina-Regular\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\"}},{\"id\":\"2ef3f987-35a2-4666-9a84-ec84d15156ea\",\"name\":\"Downloading options - over 20 colors\",\"options\":[{\"id\":\"00e99cdf-6a9c-4da6-9eac-d5751c5a8489\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#926f6f\\\\\"}\"},{\"id\":\"1ca882c1-7d15-4147-9d3c-09953b6493c6\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#883939\\\\\"}\"},{\"id\":\"0ad3d663-a44f-4ec9-9d3c-ac17a0b692af\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#efc685\\\\\"}\"},{\"id\":\"607d282c-38df-4d0c-b000-43983379aaf9\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#000000\\\\\"}\"},{\"id\":\"107d4e6a-4149-415e-a211-1acf38786c5b\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#8bf400\\\\\"}\"},{\"id\":\"dfa4b63b-f631-41de-8b60-af52b66ac0cd\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#68d8fb\\\\\"}\"},{\"id\":\"67895790-a107-4d0c-ad02-96f376ef32db\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#5072d1\\\\\"}\"},{\"id\":\"889751d5-0afc-49a9-b9de-d5d5558f90f0\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#158901\\\\\"}\"},{\"id\":\"ce49638f-c445-45d2-b3fc-58dabaf69c47\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#ffb86e\\\\\"}\"},{\"id\":\"382920cb-0820-4c0d-bf69-4d51a2a8275f\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#e62e04\\\\\"}\"},{\"id\":\"a4008263-8512-45be-a971-773e7b654ff1\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#e97878\\\\\"}\"},{\"id\":\"69052b7e-123b-4738-8782-1087d348304b\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#000000\\\\\"}\"},{\"id\":\"213d0dc7-f9f7-4253-b55a-a4635137c56e\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#763434\\\\\"}\"},{\"id\":\"9e2b3d7d-0f91-4ee6-a7b7-21e9ed06fe10\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#209866\\\\\"}\"},{\"id\":\"32be87a9-776f-4497-984f-e155e10355b8\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a35353\\\\\"}\"},{\"id\":\"46e3a38d-242d-49d9-907a-7551835877eb\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#394226\\\\\"}\"},{\"id\":\"7d7c67db-b1c7-490a-baf0-5573831ec166\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a43131\\\\\"}\"},{\"id\":\"4e1827bb-36c4-4fb6-8ae9-9bc9ba03b9b6\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a32828\\\\\"}\"},{\"id\":\"59bfb18f-5c62-48d9-b305-ae427ea38eee\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#df7777\\\\\"}\"},{\"id\":\"70b01a28-3039-4e5c-900b-3c2a2d023cc8\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#aea920\\\\\"}\"}],\"remark\":\"Download 20 colors\",\"type\":\"select-color\",\"value\":\"#926f6f\",\"extValue\":{\"color\":\"#926f6f\"}},{\"id\":\"d9ce90d4-c87e-49ed-be71-15c93acb5bd2\",\"name\":\"Downloading options - 20 pictures over\",\"options\":[{\"id\":\"1780e342-a78d-470a-ad41-2ce95c7f9215\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653927535_129da527911e4d34a92f30119f376d4c.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S6c7a6e3b400743989271107584387764w.png\\\\\",\\\\\"width\\\\\":1600,\\\\\"height\\\\\":1600}\"},{\"id\":\"6c1f1a86-048c-4dbc-86e5-a737e9d5bb3c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1111111.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\\\\\",\\\\\"width\\\\\":1410,\\\\\"height\\\\\":509}\"},{\"id\":\"1daf8188-2857-4c91-bf45-58ff1d34d2d0\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653835045_26dbcdab72424b9787341254d0e0ea94.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S220fcda251554fab8e97d6dd77811a60c.png\\\\\",\\\\\"width\\\\\":1516,\\\\\"height\\\\\":584}\"},{\"id\":\"f3cefa34-dcea-4b82-bc84-31e44e334a0d\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653309662_43151cdba0634f19ad91eb.PNG\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S7b8ae592351a498caccb48d14541b996K.png\\\\\",\\\\\"width\\\\\":750,\\\\\"height\\\\\":547}\"},{\"id\":\"8119101b-d13b-4ce5-b3d1-e7be2022b70b\",\"value\":\"{\\\\\"name\\\\\":\\\\\"2.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S7d18a0357603498eb6a8d7ca421d82b47.png\\\\\",\\\\\"width\\\\\":582,\\\\\"height\\\\\":731}\"},{\"id\":\"15142f55-15fc-414b-a2ec-33b7189dfe76\",\"value\":\"{\\\\\"name\\\\\":\\\\\"3.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sad7ae2367f804b16bea861b0b0e7eb9fp.png\\\\\",\\\\\"width\\\\\":577,\\\\\"height\\\\\":730}\"},{\"id\":\"45209a2b-9bdb-47fd-b731-017ca05f8833\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S18b40612cc8a4947876baddace2d2b0eK.png\\\\\",\\\\\"width\\\\\":582,\\\\\"height\\\\\":727}\"},{\"id\":\"e48543a2-5186-41f1-b7f8-505b223efe87\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653309662_43151cdba0634f19ad91eb.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sb0dc015d64214d43a2f9fd80d7b94288m.png\\\\\",\\\\\"width\\\\\":792,\\\\\"height\\\\\":547}\"},{\"id\":\"d4406d8b-dba2-485b-9046-dee7951669fd\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755591831002_dc0c15cb0b2e4282b3e53f4d22c2811f.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sb9248066c004453581a2c90ba585210bh.png\\\\\",\\\\\"width\\\\\":713,\\\\\"height\\\\\":534}\"},{\"id\":\"b47d94dc-960c-4d27-8733-41d3d2791afe\",\"value\":\"{\\\\\"name\\\\\":\\\\\"Sc807ffe8e723487682de902c7e366734A.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc807ffe8e723487682de902c7e366734A.png\\\\\",\\\\\"width\\\\\":1054,\\\\\"height\\\\\":1022}\"},{\"id\":\"3572435a-40c0-483d-a4b1-8a37da76406c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592550175_53d733f5aa47468ba4f9127a800f2af7.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sfaa9410863ab4c5f9de97f50c42f2ce3R.jpg\\\\\",\\\\\"width\\\\\":2048,\\\\\"height\\\\\":1536}\"},{\"id\":\"1e105f66-f1b7-4f12-a5c7-15cd226f572e\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592420123_520ce78049e34367b3b646cc2c16e238.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sf74e3e7004424b9c9c3b23bf5bedd3075.jpg\\\\\",\\\\\"width\\\\\":2048,\\\\\"height\\\\\":1536}\"},{\"id\":\"fc387d6b-08bc-479f-acb2-075c82e6e7cc\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592384154_5cb71fd8cfd545aca5faac64e85dbaf3.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S1f4b3ed830124c86af606539bed16ef8u.png\\\\\",\\\\\"width\\\\\":1440,\\\\\"height\\\\\":1080}\"},{\"id\":\"bc2de8c9-0fee-4d97-ad7e-5ce0e0771469\",\"value\":\"{\\\\\"name\\\\\":\\\\\"图生视频1.JPG\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S1183d084e8514dd69db41e30a04a6d75V.jpg\\\\\",\\\\\"width\\\\\":1920,\\\\\"height\\\\\":1080}\"},{\"id\":\"c5d0b837-5283-4889-a8d1-4560e9f35027\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755571589920_16467e73960c4367b5100d789e7d511c.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S8a925b0661174fc78a96725a18dfdea5M.png\\\\\",\\\\\"width\\\\\":937,\\\\\"height\\\\\":653}\"},{\"id\":\"4d1ba9c4-fb06-41f3-8ca8-2c26534351b2\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S260ea9cdfefb4c488876e643d81f3d11l.jpg\\\\\",\\\\\"width\\\\\":600,\\\\\"height\\\\\":600}\"},{\"id\":\"3c9bc099-a9a9-4873-9dba-5e184dc6c65c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S333e85f9e88748e49adfd73481d5dd1e0.jpg\\\\\",\\\\\"width\\\\\":600,\\\\\"height\\\\\":800}\"},{\"id\":\"b4ff3875-f7e2-47e4-9800-9fdc5b8a69af\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S0dd1a263cf9e43a8b065483258d07ff5q.png\\\\\",\\\\\"width\\\\\":680,\\\\\"height\\\\\":907}\"},{\"id\":\"3113076b-cba1-4271-aef0-c4e657b054dd\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S81a80f9ae3674097964e6c8d11a3b613g.jpg\\\\\",\\\\\"width\\\\\":800,\\\\\"height\\\\\":800}\"},{\"id\":\"1a7526e2-3291-46e2-9178-48c2686c7153\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sa38dcab4d39043eea6bb773f748c04aam.png\\\\\",\\\\\"width\\\\\":750,\\\\\"height\\\\\":907}\"}],\"remark\":\"Download pictures over 20\",\"type\":\"select-image\",\"value\":\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\",\"extValue\":{\"name\":\"1111111.png\",\"src\":\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\",\"width\":1410,\"height\":509}}]}

  


### 商品域

#### 定制商品升级流程

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_9_1758511276429__qbue.png)

#### 3.3.9 查询定制商品可定制商品/已定制商品列表

api: aliexpress.customize.product.query

为1期历史接口，用关查询定制商品可定制商品/已定制商品列表。

#### 3.3.10 提交商品定制信息新(支持关联定制模版)

api: aliexpress.customize.template.product.submit

用关联定制模版的主子id来升级标准的定制商品，该接口提交的定制商品为新版标准定制商品，升级后不支持再用旧提交接口来改成旧的标准定制商品。

提交参数里的模版主子id对应的就是定制模版查询接口数据里的main_id和sub_id。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_10_1758511299877__Sksf.png)

  


新接口在灰度放量中，未在灰度卖家调此接口会拦截报错，可找平台侧单独开白进行测试联调。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_11_1758511320828__2A6G.png)

  


#### 3.3.11 查询单个商品定制信息

api: aliexpress.customize.product.detail

针对使用新版定制模版升级的定制商品，返回数据新增定制模版主模版id和子模版id数据。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_333_1758511651509__hJZZ.png)

#### 3.3.12 提交商品定制信息

api: aliexpress.customize.product.submit

旧的定制商品提交接口，采用定制模版升级过的标准类型商品无法再调旧的定制商品提交接口来编辑标准定制信息。但该接口仍然支持编辑非标准定制信息。

isv切流过程中，未升级的商品仍然支持使用旧的定制商品提交接口来加入标准定制升级，切流结束后，则未升级的商品必须使用新接口来加入标准定制，旧接口加入标准定制则报错。如果是加入非标准定制则旧接口使用不受影响。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4444_1758511686665__nEcB.png)

  


已绑定定制模版商品调旧提交接口修改标准定制信息报错拦截

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5555_1758511734166__uaRP.png)

  


isv切流完成后用旧接口加入标准定制报错拦截

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6666_1758511776039__UWZK.png)

#### ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7777_1758511806644__jj7V.png)

  


  


  


新接口在灰度放量中，未在灰度卖家调此接口会拦截报错，可找平台侧单独开白进行测试联调。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_8888_1758511840758__j2Sa.png)

### 交易域

#### 3.3.13 查询交易订单详情

**API：** aliexpress.trade.new.redefining.findorderbyid

接口文档：[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)

定制商品详细信息支持isv查询，订单支持返回定制信息id

实现方式：ERP通过交易订单输入订单号查询定制信息id，通过定制信息id查询定制域接口获取具体定制文字或图片的详细信息

返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_18_1758511852255__9frD.png)

#### 3.3.14 查询交易订单列表

**API：** aliexpress.trade.seller.orderlist.get

接口文档：[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)

查询订单列表，支持通过该接口批量查询到订单以及该批订单下的定制信息ID

实现方式：ERP通过订单列表里的定制信息id，查询定制域接口获取具体定制文字或图片的详细信息

返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_19_1758511889065__Au29.png)

---

## 中文原文

# 1、业务背景和价值 

定制产品1.0和2.0已经于2024-7月/2025-1月分别上线，已经实现定制品标签能力建设，并完成供应链、商家侧、用户侧、服务履约的全链路基础建设。

  


为实现进一步提升商家效率、优化用户体验的需求，2025-9月速卖通针对定制产品全链路实现了新升级；商家构建定制系统（商家设计、页面搭建、用户定制）；** _图层化设计 &可视化搭建_**的方式打通商家和用户，商家用户所见即所得；商家可借助AI模版完成设计模版和功能模版的** _SKU批量集成铺货_** ；可快速迭代丰富组件，拓宽定制垂直品类；

  


**定制产品1.0 &2.0api接口已经与2025-2月对ISV伙伴开放使用，****现阶段需补充新增3.0接口，保障商家更高效处理定制商品，提升使用效率；**

  


#  2、时间节奏

2.1**、项目范围：** POP跨境非仓发商家

2.2、**卖家工作台上线时间：**

**2025/09/02上线 _（现阶段灰测5000家商家）_ 、预计2025/09/30前完成全量商家覆盖**

**<https://rule.aliexpress.com/rule-channels/36963666/174954990>**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1758510409050__c1XW.png)

2.3、ISV灰测逻辑：**灰测逻辑很重要，任何信息GAP都会导致极大影响** ，

  1. 常规：允许ISV自由测试，ISV可以选择对接或者不对接
  2. 复杂：允许ISV自由测试，平台限定某个时间节点ISV必须完成改造（一般是API上线后的第30天），否则到期就报错或者功能阻断
  3. 极端：针对某个逻辑或者值调整后卖家工作台和API同时生效的项目，ISV需要提供愿意配合的真实商家cnid给到平台技术进行加白，加白后才能进行功能测试



2.4、**API上线时间（ISV可以正式调用的时间）：****2025/09/09**

2.5、**其他注意事项，如有请补充：****新增API接口需与原有定制品接口同时保留、商家迁移期3-6个月后下线原有老定制品接口**

#  3、API及改动点

## 3.1 业务流程图

## ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1758510518927__8R1A.png)

## 3.2 卖家工作台DEMO

[【个性化定制】速卖通定制模板搭建教程- POP跨境](https://www.yuque.com/tianqing-dl2ii/rhop4q/asi2zhz14d7v551r?singleDoc#)

**卖家侧-可通过设计模板搭建实现批量关联商品、商家端前端定制商品效果预览 _（点击展开）_**

  1. 设计模板



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1758510532128__GPn6.png)

  1. 定制搭建能力（组件模块）



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1758510546160__i9sz.png)

  1. 定制关联



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1758510564826__AOo2.png)

## 3.3 API介绍

### 开放API使用步骤

  1. 商家在**AE卖家中心-商品管理-定制商品-管理定制搭建-新建定制设计模板** 进行创建定制设计模板、完成后保存。因为定制设计模板的交互较复杂，开发平台不提供保存接口，仅提供列表查询、详情查询。
  2. 创建或修改定制搭建模板，定制搭建模板中需关联定制设计模板，用于替换图层、文案等元素。开放平台提供列表查询、详情查询、配置项查询、保存、删除接口。
  3. 给商品绑定定制搭建模板，绑定后经审核通过即生效，如果绑定后再次修改定制搭建模板，则商品需要重新送审。开放平台提供绑定接口。



PS：API使用逻辑可参照上述速卖通定制模板搭建教程，定制流程比较复杂，建议前后端开发同学在AE平台上体验一遍创建设计模板、创建定制模板、商品绑定模板的全流程，以便更好理解定制逻辑。

注意：多个接口入参中涉及填写商家侧的图片url，上传图片请使用开放平台提供的工具方法：`aliexpress.photobank.redefining.uploadimageforsdk`。

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 提交商品定制信息新(支持关联定制模版)| aliexpress.customize.template.product.submit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.template.product.submit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.template.product.submit&methodType=GET/POST)| 新定制商品提交接口，采用定制模版来升级标准定制商品用此接口。  
2| 查询单个商品定制信息| aliexpress.customize.product.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.detail&methodType=GET/POST)| 已有接口，出参新增定制模版主模版id和子模版id字段。  
3| 提交商品定制信息| aliexpress.customize.product.submit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.submit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.submit&methodType=GET/POST)| 旧定制商品提交接口，无改造， 内部新增校验逻辑。  
4| 查询定制商品可定制商品/已定制商品列表| aliexpress.customize.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.customize.product.query&methodType=GET/POST)| 旧接口，查询可定制/已定制商品列表，无改造  
5| 查询新版定制设计模板列表| aliexpress.product.customize.design.template.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST)| 新增接口  
6| 查询新版设计模板内容| aliexpress.product.customize.design.template.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST)| 新增接口  
7| 查询新版定制模板列表| aliexpress.product.customize.template.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST)| 新增接口  
8| 查询新版定制模板详情| aliexpress.product.customize.template.detail| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST)| 新增接口  
9| 保存新版定制模板| aliexpress.product.customize.template.save| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST)| 新增接口  
10| 删除新版定制模板| aliexpress.product.customize.template.delete| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST)| 新增接口  
11| 查询新版定制配置项| aliexpress.product.customize.template.config| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST)| 新增接口  
12| 查询定制商品订单关联的用户定制数据| aliexpress.product.customize.data.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET)| 接口已兼容了新老定制模板下的用户定制数据。若商家仍使用老定制模板，不需感知本次更新；若商家使用了新定制模板，需消费新模板字段，详细说明见下文。  
13| 查询交易订单详情| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 历史接口，支持查询交易订单上定制信息  
14| 查询交易订单列表| aliexpress.trade.seller.orderlist.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)| 历史接口，支持查询交易订单上定制信息  
  
### 定制域

#### 3.3.1 查询新版定制设计模板列表

**API：** aliexpress.product.customize.design.template.list

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.list&methodType=GET/POST)

查询时可选填out_biz_id、search_key。out_biz_id一般不需要感知，在创建设计模板后生成。search_key是商家填的模板名称，如果有诉求可以按模板名称进行查询。id是设计模板的唯一键，在【查询新版设计模板内容】的接口把此id填入template_id。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1758510589989__hqqU.png)

#### 3.3.2 查询新版设计模板内容

**API：** aliexpress.product.customize.design.template.detail

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.design.template.detail&methodType=GET/POST)

根据【查询新版定制设计模板列表】接口查出的id填到template_id，查询该设计模板的内容。need_content根据需要填true/false。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_设计模版内容_1758510790404__FR1O.png)

#### 3.3.3 查询新版定制模板列表

**API：** aliexpress.product.customize.template.list

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.list&methodType=GET/POST)

search_key选填，是定制搭建模板的名称，可按名称搜索。返回的main_id是该定制搭建模板不变的ID，用于商品绑定模板。sub_id是该定制搭建模板当前版本的ID，每次更新该定制搭建模板将生成新的sub_id。【查询新版定制模板详情】中把main_id传过去。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询新版定制模版列表_1758510892966__ox0g.png)

#### 3.3.4 查询新版定制模板详情

**API：** aliexpress.product.customize.template.detail

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.detail&methodType=GET/POST)

定制项类型。preview： 预览组件； text：文本组件； image-upload：图片上传组件； select-text： 单选组件-文本；select-font： 单选组件-字体； select-color： 单选组件-颜色； select-image： 单选组件-图片

不同定制项类型的attributes不同。

  1. image-upload：{"cutOut":true,"aiMaterial":true,"backgroundRemoval":true}。
  2. text：{"maxLength":40}



不同定制项类型的options的value不同。

  1. select-text： "{\"text\":\"值\"}"
  2. select-font： "{\"fontFamily\":\"Airfool\",\"fontId\":\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\",\"name\":\"Airfool\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\"}"
  3. select-color： "{\"color\":\"#e97878\"}"
  4. select-image："{\"name\":\"511R08A1761X3389_E01.JPEG\",\"src\":\"https://ae01.alicdn.com/kf/Sd25a7690f6b045ff9445f59f4faf614ar.jpeg\",\"width\":1125,\"height\":1125}"



image-upload有children，用于绑定多个模板图层。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询定制模版详情_1758510941478__wuoP.png)

#### 3.3.5 保存新版定制模板

**API：** aliexpress.product.customize.template.save

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.save&methodType=GET/POST)

定制项类型。preview： 预览组件； text：文本组件； image-upload：图片上传组件； select-text： 单选组件-文本；select-font： 单选组件-字体； select-color： 单选组件-颜色； select-image： 单选组件-图片

不同定制项类型的attributes不同。

  1. image-upload：{"cutOut":true,"aiMaterial":true,"backgroundRemoval":true}。
  2. text：{"maxLength":40}



不同定制项类型的options的value不同。

  1. select-text： "{\"text\":\"值\"}"
  2. select-font： "{\"fontFamily\":\"Airfool\",\"fontId\":\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\",\"name\":\"Airfool\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\"}" 
  3. select-color： "{\"color\":\"#e97878\"}" 
  4. select-image："{\"name\":\"511R08A1761X3389_E01.JPEG\",\"src\":\"https://ae01.alicdn.com/kf/Sd25a7690f6b045ff9445f59f4faf614ar.jpeg\",\"width\":1125,\"height\":1125}"



image-upload有children，用于绑定多个模板图层。

如果是第一次创建保存，没有main_id不用传，如果是更新，要传main_id。

入参中的components是定制组件，不用填，接口中用做结构示意，实际请求时把components转JSONString填到content。

**校验逻辑：**

**1.最多10个组件（** components.size<=10**）**

**2.image-upload、select-text、select-font、select-color、select-image：一个组件最多20个选项、选项不重复。**

**3.image-upload：每个选项必须来自同一设计模板、每个选项必须来自不同图层**

**4.多个select-text/text的图层不重复**

**5.多个select-color的图层不重复**

**6.多个select-font的图层不重复**

**7.多个preview的图层不重复**

**8.多个select-image的图层不重复**

**9.image-upload、select-image、preview必须关联设计元素**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_保存定制模版_1758510985034__230K.png)

  


####  3.3.6 删除新版定制模板

**API：** aliexpress.product.customize.template.delete

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.delete&methodType=GET/POST)

根据main_id删除定制模板

  


#### 3.3.7 查询新版定制配置项

**API：** aliexpress.product.customize.template.config

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.template.config&methodType=GET/POST)

目前仅支持查询字体，"biz_key":"customize-font"

#### 3.3.8 查询定制商品订单关联的用户定制数据

**API：** aliexpress.product.customize.data.query

接口文档：[https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.customize.data.query&methodType=GET)

接口已兼容了新老定制模板下的用户定制数据。若商家仍使用老定制模板，不需感知本次更新；若商家使用了新定制模板，需消费新模板字段（下图红框内字段）。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1758511084267__BfPf.png)

customize_template_tag是模板类型，本次新定制的模板类型是TEMPLATE，其余是老定制。

customize_items_json是components+用户填的信息结合得到的对象转string。比起components字段多了**value和extValue，** 是用户填的数据。比如

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_21_1758511185649__JdQs.png)

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_22_1758511199988__qkaM.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_23_1758511212014__Osds.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_24_1758511249691__Cu4Q.png)

完整的customize_items_json例子：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{\"components\":[{\"id\":\"633185c3-fbe7-478a-8022-bd7fbde73347\",\"name\":\"Preview test 1\",\"outBizId\":\"jj9EhTRTZN\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/S2e6ec00c40d249c59ab8164bae9202199.png\",\"templateId\":\"10000054004360\",\"templateName\":\"未命名未名城\",\"type\":\"preview\"},{\"id\":\"035a1532-8529-45d5-a422-d313a5c0850e\",\"name\":\"Downloading options - over 20 text\",\"options\":[{\"id\":\"eb0708ac-56ad-450f-bc6c-7bcd60763bee\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 1\\\\\"}\"},{\"id\":\"2005205e-2bd0-4aa5-bf13-ee8323000e13\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 2\\\\\"}\"},{\"id\":\"7a397e71-d91e-4054-ab72-469186973910\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 3\\\\\"}\"},{\"id\":\"cad5b342-609d-4354-a92e-82583ac50dbd\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 4\\\\\"}\"},{\"id\":\"c490bbae-548c-4189-b970-680906f2f151\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 5\\\\\"}\"},{\"id\":\"d5cb09de-41e4-4968-8400-132cca26dd5f\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 6\\\\\"}\"},{\"id\":\"b6f15450-de47-4849-95ee-84bb7fc6df17\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 7\\\\\"}\"},{\"id\":\"a4b28c9c-a269-4767-9f60-8a91c7423230\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 8\\\\\"}\"},{\"id\":\"2766be30-d80e-4f92-b96c-18c72f694011\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 9\\\\\"}\"},{\"id\":\"9e084cd8-b8f6-4348-90bf-60f4e849980c\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 10\\\\\"}\"},{\"id\":\"c4ce11f4-2804-4012-98bb-3ed2d12a7871\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 11\\\\\"}\"},{\"id\":\"0bda6ed5-34f4-4cec-a4a7-f961bce67a67\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 12\\\\\"}\"},{\"id\":\"0f808c58-be01-4a4d-9f1e-6619182b04e6\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 13\\\\\"}\"},{\"id\":\"4f3c22d4-8619-468f-a115-a444b5beb128\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 14\\\\\"}\"},{\"id\":\"64a9b96e-39ed-4ad6-94a9-8d8656391e38\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 15\\\\\"}\"},{\"id\":\"c23e1719-d458-42a7-b569-45c6c78c5475\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 16\\\\\"}\"},{\"id\":\"727efc0a-11e7-4709-bf0d-a6f07336ab9a\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 17\\\\\"}\"},{\"id\":\"c8d2cd6b-ce36-4431-93b5-4ea47542a7f8\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 18\\\\\"}\"},{\"id\":\"2a79ad0a-5001-4ecf-ac65-4e14927159d4\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test 19\\\\\"}\"},{\"id\":\"d4b8f234-94d0-48a6-ad5b-495302b7352c\",\"value\":\"{\\\\\"text\\\\\":\\\\\"Test20\\\\\"}\"}],\"remark\":\"Download text for more than 20\",\"type\":\"select-text\",\"value\":\"Test 1\",\"extValue\":{\"text\":\"Test 1\"}},{\"id\":\"06d97900-b653-4bf1-b36b-00b3b9e49365\",\"name\":\"Downloading options - 20 fonts over\",\"options\":[{\"id\":\"0da5f204-ff4e-412d-8e8d-2795683198e4\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"3dbe6ff6-b1cd-495b-ace4-799f4a8e6a50\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"ac5d5048-9867-416c-b3c0-45f1cfeb9837\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Airfool\\\\\",\\\\\"fontId\\\\\":\\\\\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\\\\\",\\\\\"name\\\\\":\\\\\"Airfool\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\\\\\"}\"},{\"id\":\"cbb26190-179a-43c2-a9e3-93dc03950127\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bagnard Sans Regular\\\\\",\\\\\"fontId\\\\\":\\\\\"973714d3-a5a9-4f15-9faa-49813f5ad524\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S78b9a1d4ee1145178646a49fda0b39f96.otf\\\\\",\\\\\"name\\\\\":\\\\\"BagnardSans\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sce58b744825b4b0b8b1e9b8e5bcbee1cw.svg\\\\\"}\"},{\"id\":\"220d63a9-d654-41d7-a1c3-829a9532d6bc\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bahiana\\\\\",\\\\\"fontId\\\\\":\\\\\"e33cd616-52e2-4a39-b510-3ac42e2931dd\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa2e065cf84fc44379c7efd5cad6de2730.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Bahiana-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S799eebceccb24bdcb073664740e0ceedj.svg\\\\\"}\"},{\"id\":\"ba0b4298-35e1-48f8-8592-81be4f645e98\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Black Han Sans\\\\\",\\\\\"fontId\\\\\":\\\\\"480ecb41-db3e-48bb-8d65-a79167f99716\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S675fa82bd0a14c9aac5810ebaa89ae6bI.ttf\\\\\",\\\\\"name\\\\\":\\\\\"BlackHanSans-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S9413412fa9e4456e9d056ba7ce6eace7I.svg\\\\\"}\"},{\"id\":\"76a2262b-af71-47ff-a64a-e26f06855138\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Career\\\\\",\\\\\"fontId\\\\\":\\\\\"58b48752-f2e0-4839-8e44-9c4212cd3fc2\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S8633c86839c348c4b98ff776e81456a3Z.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Career\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Medium\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Scc48863afa2e4844a6cac4d1e046b49cZ.svg\\\\\"}\"},{\"id\":\"42aad9b6-665a-4231-86dc-9622edae33fc\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"CorporateURWReg\\\\\",\\\\\"fontId\\\\\":\\\\\"2d1cee72-f875-4b41-a338-178c7cf944d8\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S43fed3abc1ae4fe9b5987d5dfdc69a2ae.otf\\\\\",\\\\\"name\\\\\":\\\\\"CorporateURW-Reg\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2a57db226a8045e88a99a6792e66bebco.svg\\\\\"}\"},{\"id\":\"da9f60d2-cf35-4ac3-aa91-f224a0c47faf\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Creepster\\\\\",\\\\\"fontId\\\\\":\\\\\"286427ee-4023-4932-9366-6bfda8403cec\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa180e91533554b399fa9588bf9cebb3dr.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Creepster-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S86b7165a6a464d9b871045671b3a5080z.svg\\\\\"}\"},{\"id\":\"9abc7a65-269f-4fa7-9290-2ceef6d608ba\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Cute Aurora\\\\\",\\\\\"fontId\\\\\":\\\\\"c75a3717-3d47-4316-b0ad-aea4214de3cf\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S784ae937c1714b7b93ebab859983f643i.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Cute_Aurora_demo\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S9f84ca84de6d4943a5779b8b8274b0fe6.svg\\\\\"}\"},{\"id\":\"916c7ce5-7273-4b5e-8136-6f1503b01925\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"DIN OT\\\\\",\\\\\"fontId\\\\\":\\\\\"fe415074-bec9-4f33-9612-14bd6f436aa9\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S145fcd5f7c6a4dae9399baa8c3f8aa77C.otf\\\\\",\\\\\"name\\\\\":\\\\\"DINOT-Bold\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Bold\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S2129bb9b8e4f4bf7984a0092e91b6941T.svg\\\\\"}\"},{\"id\":\"80f3bb2a-fe2e-4b0f-8a1e-0342e549b109\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Dancing Script\\\\\",\\\\\"fontId\\\\\":\\\\\"4b5019db-9b72-40a4-9992-966cc35c8719\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sf2daf08f6eb64b9f94716fb733813cffi.ttf\\\\\",\\\\\"name\\\\\":\\\\\"DancingScript-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Se51a3333a5e3405b8560f950b2587b2aY.svg\\\\\"}\"},{\"id\":\"8e85ff51-c3d5-4ee0-b908-466910e7e3ec\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"806c03f2-9ef0-4a46-9e42-8ff1796a398d\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Adamina\\\\\",\\\\\"fontId\\\\\":\\\\\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Adamina-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\\\\\"}\"},{\"id\":\"9f1c8856-d72e-45fc-a0ec-307b4d200d67\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bagnard Sans Regular\\\\\",\\\\\"fontId\\\\\":\\\\\"973714d3-a5a9-4f15-9faa-49813f5ad524\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S78b9a1d4ee1145178646a49fda0b39f96.otf\\\\\",\\\\\"name\\\\\":\\\\\"BagnardSans\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sce58b744825b4b0b8b1e9b8e5bcbee1cw.svg\\\\\"}\"},{\"id\":\"135b9f07-b758-434f-ac99-dddc2f196737\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Bahiana\\\\\",\\\\\"fontId\\\\\":\\\\\"e33cd616-52e2-4a39-b510-3ac42e2931dd\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sa2e065cf84fc44379c7efd5cad6de2730.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Bahiana-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S799eebceccb24bdcb073664740e0ceedj.svg\\\\\"}\"},{\"id\":\"9009302e-75b1-4c04-97c0-bcc9122ea0b0\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Nobile\\\\\",\\\\\"fontId\\\\\":\\\\\"66c6c2f8-5213-4197-95f4-7267cd09951b\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S3b72480829b144f2a7932570553c27ecA.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Nobile-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S8490c62cbbc84586b48620bbdd0e052eI.svg\\\\\"}\"},{\"id\":\"93b20c56-d029-4d81-97f9-951c67251b63\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Roboto Black\\\\\",\\\\\"fontId\\\\\":\\\\\"6d9d8825-09ed-4c75-9b09-8e5a83f48c04\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sb6d2c273b57d44f2ac2610d80c71868cz.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Roboto-BlackItalic\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Italic\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S569eb2ec85124d49a157ec4e0008c1f4m.svg\\\\\"}\"},{\"id\":\"655e5ad6-e454-4a65-b068-f087ebbc3679\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Krisha\\\\\",\\\\\"fontId\\\\\":\\\\\"da2092ac-e4b9-4fc5-8c1e-fd0ecbfbfa1f\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S5dd0be9046024a18bfdfc9d5b4714fa3N.otf\\\\\",\\\\\"name\\\\\":\\\\\"Krisha-Regular\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Regular\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S5acf5720426f4118948a2b16fe49236eF.svg\\\\\"}\"},{\"id\":\"69ae62ad-633a-4660-929a-ff0a57ba4b48\",\"value\":\"{\\\\\"fontFamily\\\\\":\\\\\"Oswald\\\\\",\\\\\"fontId\\\\\":\\\\\"1a084076-fc87-4a1d-9752-c8daef7a4a40\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sb114425053a64d709b50c72683dcf3b36.ttf\\\\\",\\\\\"name\\\\\":\\\\\"Oswald-Bold\\\\\",\\\\\"fontStyle\\\\\":\\\\\"Bold\\\\\",\\\\\"pcThumbnail\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/S537e2074c13248fdbfecabb0cb7ebd87l.svg\\\\\"}\"}],\"remark\":\"Download the fonts over 20\",\"type\":\"select-font\",\"value\":\"Adamina-Regular\",\"extValue\":{\"fontFamily\":\"Adamina\",\"fontId\":\"979cee56-edd1-4f20-b309-3d4dd41cf5f4\",\"src\":\"https://ae-pic-a1.aliexpress-media.com/kf/Sc846bf609f7c48c298cc6829fc725ce61.ttf\",\"name\":\"Adamina-Regular\",\"fontStyle\":\"Regular\",\"pcThumbnail\":\"https://ae-pic-a1.aliexpress-media.com/kf/Sbdc83ea29fb44a5187e4cc82ce695f86i.svg\"}},{\"id\":\"2ef3f987-35a2-4666-9a84-ec84d15156ea\",\"name\":\"Downloading options - over 20 colors\",\"options\":[{\"id\":\"00e99cdf-6a9c-4da6-9eac-d5751c5a8489\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#926f6f\\\\\"}\"},{\"id\":\"1ca882c1-7d15-4147-9d3c-09953b6493c6\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#883939\\\\\"}\"},{\"id\":\"0ad3d663-a44f-4ec9-9d3c-ac17a0b692af\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#efc685\\\\\"}\"},{\"id\":\"607d282c-38df-4d0c-b000-43983379aaf9\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#000000\\\\\"}\"},{\"id\":\"107d4e6a-4149-415e-a211-1acf38786c5b\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#8bf400\\\\\"}\"},{\"id\":\"dfa4b63b-f631-41de-8b60-af52b66ac0cd\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#68d8fb\\\\\"}\"},{\"id\":\"67895790-a107-4d0c-ad02-96f376ef32db\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#5072d1\\\\\"}\"},{\"id\":\"889751d5-0afc-49a9-b9de-d5d5558f90f0\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#158901\\\\\"}\"},{\"id\":\"ce49638f-c445-45d2-b3fc-58dabaf69c47\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#ffb86e\\\\\"}\"},{\"id\":\"382920cb-0820-4c0d-bf69-4d51a2a8275f\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#e62e04\\\\\"}\"},{\"id\":\"a4008263-8512-45be-a971-773e7b654ff1\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#e97878\\\\\"}\"},{\"id\":\"69052b7e-123b-4738-8782-1087d348304b\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#000000\\\\\"}\"},{\"id\":\"213d0dc7-f9f7-4253-b55a-a4635137c56e\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#763434\\\\\"}\"},{\"id\":\"9e2b3d7d-0f91-4ee6-a7b7-21e9ed06fe10\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#209866\\\\\"}\"},{\"id\":\"32be87a9-776f-4497-984f-e155e10355b8\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a35353\\\\\"}\"},{\"id\":\"46e3a38d-242d-49d9-907a-7551835877eb\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#394226\\\\\"}\"},{\"id\":\"7d7c67db-b1c7-490a-baf0-5573831ec166\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a43131\\\\\"}\"},{\"id\":\"4e1827bb-36c4-4fb6-8ae9-9bc9ba03b9b6\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#a32828\\\\\"}\"},{\"id\":\"59bfb18f-5c62-48d9-b305-ae427ea38eee\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#df7777\\\\\"}\"},{\"id\":\"70b01a28-3039-4e5c-900b-3c2a2d023cc8\",\"value\":\"{\\\\\"color\\\\\":\\\\\"#aea920\\\\\"}\"}],\"remark\":\"Download 20 colors\",\"type\":\"select-color\",\"value\":\"#926f6f\",\"extValue\":{\"color\":\"#926f6f\"}},{\"id\":\"d9ce90d4-c87e-49ed-be71-15c93acb5bd2\",\"name\":\"Downloading options - 20 pictures over\",\"options\":[{\"id\":\"1780e342-a78d-470a-ad41-2ce95c7f9215\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653927535_129da527911e4d34a92f30119f376d4c.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S6c7a6e3b400743989271107584387764w.png\\\\\",\\\\\"width\\\\\":1600,\\\\\"height\\\\\":1600}\"},{\"id\":\"6c1f1a86-048c-4dbc-86e5-a737e9d5bb3c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1111111.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\\\\\",\\\\\"width\\\\\":1410,\\\\\"height\\\\\":509}\"},{\"id\":\"1daf8188-2857-4c91-bf45-58ff1d34d2d0\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653835045_26dbcdab72424b9787341254d0e0ea94.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S220fcda251554fab8e97d6dd77811a60c.png\\\\\",\\\\\"width\\\\\":1516,\\\\\"height\\\\\":584}\"},{\"id\":\"f3cefa34-dcea-4b82-bc84-31e44e334a0d\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653309662_43151cdba0634f19ad91eb.PNG\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S7b8ae592351a498caccb48d14541b996K.png\\\\\",\\\\\"width\\\\\":750,\\\\\"height\\\\\":547}\"},{\"id\":\"8119101b-d13b-4ce5-b3d1-e7be2022b70b\",\"value\":\"{\\\\\"name\\\\\":\\\\\"2.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S7d18a0357603498eb6a8d7ca421d82b47.png\\\\\",\\\\\"width\\\\\":582,\\\\\"height\\\\\":731}\"},{\"id\":\"15142f55-15fc-414b-a2ec-33b7189dfe76\",\"value\":\"{\\\\\"name\\\\\":\\\\\"3.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sad7ae2367f804b16bea861b0b0e7eb9fp.png\\\\\",\\\\\"width\\\\\":577,\\\\\"height\\\\\":730}\"},{\"id\":\"45209a2b-9bdb-47fd-b731-017ca05f8833\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S18b40612cc8a4947876baddace2d2b0eK.png\\\\\",\\\\\"width\\\\\":582,\\\\\"height\\\\\":727}\"},{\"id\":\"e48543a2-5186-41f1-b7f8-505b223efe87\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755653309662_43151cdba0634f19ad91eb.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sb0dc015d64214d43a2f9fd80d7b94288m.png\\\\\",\\\\\"width\\\\\":792,\\\\\"height\\\\\":547}\"},{\"id\":\"d4406d8b-dba2-485b-9046-dee7951669fd\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755591831002_dc0c15cb0b2e4282b3e53f4d22c2811f.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sb9248066c004453581a2c90ba585210bh.png\\\\\",\\\\\"width\\\\\":713,\\\\\"height\\\\\":534}\"},{\"id\":\"b47d94dc-960c-4d27-8733-41d3d2791afe\",\"value\":\"{\\\\\"name\\\\\":\\\\\"Sc807ffe8e723487682de902c7e366734A.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae-pic-a1.aliexpress-media.com/kf/Sc807ffe8e723487682de902c7e366734A.png\\\\\",\\\\\"width\\\\\":1054,\\\\\"height\\\\\":1022}\"},{\"id\":\"3572435a-40c0-483d-a4b1-8a37da76406c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592550175_53d733f5aa47468ba4f9127a800f2af7.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sfaa9410863ab4c5f9de97f50c42f2ce3R.jpg\\\\\",\\\\\"width\\\\\":2048,\\\\\"height\\\\\":1536}\"},{\"id\":\"1e105f66-f1b7-4f12-a5c7-15cd226f572e\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592420123_520ce78049e34367b3b646cc2c16e238.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sf74e3e7004424b9c9c3b23bf5bedd3075.jpg\\\\\",\\\\\"width\\\\\":2048,\\\\\"height\\\\\":1536}\"},{\"id\":\"fc387d6b-08bc-479f-acb2-075c82e6e7cc\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755592384154_5cb71fd8cfd545aca5faac64e85dbaf3.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S1f4b3ed830124c86af606539bed16ef8u.png\\\\\",\\\\\"width\\\\\":1440,\\\\\"height\\\\\":1080}\"},{\"id\":\"bc2de8c9-0fee-4d97-ad7e-5ce0e0771469\",\"value\":\"{\\\\\"name\\\\\":\\\\\"图生视频1.JPG\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S1183d084e8514dd69db41e30a04a6d75V.jpg\\\\\",\\\\\"width\\\\\":1920,\\\\\"height\\\\\":1080}\"},{\"id\":\"c5d0b837-5283-4889-a8d1-4560e9f35027\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1755571589920_16467e73960c4367b5100d789e7d511c.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S8a925b0661174fc78a96725a18dfdea5M.png\\\\\",\\\\\"width\\\\\":937,\\\\\"height\\\\\":653}\"},{\"id\":\"4d1ba9c4-fb06-41f3-8ca8-2c26534351b2\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S260ea9cdfefb4c488876e643d81f3d11l.jpg\\\\\",\\\\\"width\\\\\":600,\\\\\"height\\\\\":600}\"},{\"id\":\"3c9bc099-a9a9-4873-9dba-5e184dc6c65c\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S333e85f9e88748e49adfd73481d5dd1e0.jpg\\\\\",\\\\\"width\\\\\":600,\\\\\"height\\\\\":800}\"},{\"id\":\"b4ff3875-f7e2-47e4-9800-9fdc5b8a69af\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S0dd1a263cf9e43a8b065483258d07ff5q.png\\\\\",\\\\\"width\\\\\":680,\\\\\"height\\\\\":907}\"},{\"id\":\"3113076b-cba1-4271-aef0-c4e657b054dd\",\"value\":\"{\\\\\"name\\\\\":\\\\\"大服饰-流行饰品-手链.jpg\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/S81a80f9ae3674097964e6c8d11a3b613g.jpg\\\\\",\\\\\"width\\\\\":800,\\\\\"height\\\\\":800}\"},{\"id\":\"1a7526e2-3291-46e2-9178-48c2686c7153\",\"value\":\"{\\\\\"name\\\\\":\\\\\"1.png\\\\\",\\\\\"src\\\\\":\\\\\"https://ae01.alicdn.com/kf/Sa38dcab4d39043eea6bb773f748c04aam.png\\\\\",\\\\\"width\\\\\":750,\\\\\"height\\\\\":907}\"}],\"remark\":\"Download pictures over 20\",\"type\":\"select-image\",\"value\":\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\",\"extValue\":{\"name\":\"1111111.png\",\"src\":\"https://ae01.alicdn.com/kf/Se4126b3fe8b4496d8297a56f2a303b1er.png\",\"width\":1410,\"height\":509}}]}

  


### 商品域

#### 定制商品升级流程

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_9_1758511276429__qbue.png)

#### 3.3.9 查询定制商品可定制商品/已定制商品列表

api: aliexpress.customize.product.query

为1期历史接口，用关查询定制商品可定制商品/已定制商品列表。

#### 3.3.10 提交商品定制信息新(支持关联定制模版)

api: aliexpress.customize.template.product.submit

用关联定制模版的主子id来升级标准的定制商品，该接口提交的定制商品为新版标准定制商品，升级后不支持再用旧提交接口来改成旧的标准定制商品。

提交参数里的模版主子id对应的就是定制模版查询接口数据里的main_id和sub_id。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_10_1758511299877__Sksf.png)

  


新接口在灰度放量中，未在灰度卖家调此接口会拦截报错，可找平台侧单独开白进行测试联调。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_11_1758511320828__2A6G.png)

  


#### 3.3.11 查询单个商品定制信息

api: aliexpress.customize.product.detail

针对使用新版定制模版升级的定制商品，返回数据新增定制模版主模版id和子模版id数据。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_333_1758511651509__hJZZ.png)

#### 3.3.12 提交商品定制信息

api: aliexpress.customize.product.submit

旧的定制商品提交接口，采用定制模版升级过的标准类型商品无法再调旧的定制商品提交接口来编辑标准定制信息。但该接口仍然支持编辑非标准定制信息。

isv切流过程中，未升级的商品仍然支持使用旧的定制商品提交接口来加入标准定制升级，切流结束后，则未升级的商品必须使用新接口来加入标准定制，旧接口加入标准定制则报错。如果是加入非标准定制则旧接口使用不受影响。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4444_1758511686665__nEcB.png)

  


已绑定定制模版商品调旧提交接口修改标准定制信息报错拦截

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5555_1758511734166__uaRP.png)

  


isv切流完成后用旧接口加入标准定制报错拦截

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6666_1758511776039__UWZK.png)

#### ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7777_1758511806644__jj7V.png)

  


  


  


新接口在灰度放量中，未在灰度卖家调此接口会拦截报错，可找平台侧单独开白进行测试联调。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_8888_1758511840758__j2Sa.png)

### 交易域

#### 3.3.13 查询交易订单详情

**API：** aliexpress.trade.new.redefining.findorderbyid

接口文档：[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)

定制商品详细信息支持isv查询，订单支持返回定制信息id

实现方式：ERP通过交易订单输入订单号查询定制信息id，通过定制信息id查询定制域接口获取具体定制文字或图片的详细信息

返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_18_1758511852255__9frD.png)

#### 3.3.14 查询交易订单列表

**API：** aliexpress.trade.seller.orderlist.get

接口文档：[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)

查询订单列表，支持通过该接口批量查询到订单以及该批订单下的定制信息ID

实现方式：ERP通过订单列表里的定制信息id，查询定制域接口获取具体定制文字或图片的详细信息

返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

# ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_19_1758511889065__Au29.png)
