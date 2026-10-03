# GPSR-ISV技术方案-V2.0

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1726
- **Section**: All Announcements
- **docId**: 1726
- **Author**: WB855413
- **Last modified**: 2024-10-30 10:02:08
- **Views**: 5845

---

GPSR-ISV技术方案-V2.0

---

## 中文原文

## 背景

  


欧盟新颁布的《通用产品安全法规》（[GPSR](https://commission.europa.eu/business-economy-euro/product-safety-and-requirements/product-safety/general-product-safety-regulation_en) \- General Product Safety Regulation）将于 _2024年12月13日正式实施_ ，要求卖向欧盟和英国的商品需要具备符合法规要求的欧盟责任人和制造商等信息，且欧盟责任人、制造商和商品其他信息（如型号/批号/序列号，警示语等）需要展示在商品实物标签中。

除了部分特殊品类外，平台全量实物商品均需满足GPSR合规要求，涉及绝大多数叶子类目，对商家影响极大。

针对未按照法规要求完成合规（提交欧盟责任人和制造商信息、完成商品绑定、打印实物标签并拍照上传）的** _新发商品_** ，平台预计将于915开始执行新发品屏蔽。

因目前商家后台和isv发品页面** _无制造商信息采集入口_** ，急需ISV伙伴开发相关能力帮助商家在新发品环节可以完成合规（欧代和制造商信息绑定）；

  


**项目范围：POP（含跨境和本地），半托管，全托管，海外托管（含跨境和本地）**

##   


##   


二、产品需求

###   


### 1、需求简介--FOR商品域

  1. ①商品发布页新增制造商信息采集入口，如下demo图；--（本期新增）
  2. ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1730253698835__lH5D.png)
  3. ②商品相关接口增加制造商信息--（1期迭代/优化需求）
  4. ③单独开放欧盟责任人关联商品接口--（1期迭代/优化需求）
  5. ~~④商品如更改了欧代或者制造商绑定关系，需要给isv推送相关信息--（1期迭代/优化需求）~~



##   


  


###  2、平台开发节奏

  1. 商家后台是否开发：是
  2. 商家后台上线时间：914
  3. API上线时间：914



###   


  


### 3、技术对接接口

####   


#### 商品相关接口增加制造商信息（14号上线）

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 出参新增manufacturer_id，制造商id字段，返回制造商信息  
  
2| pop商品发布| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
3| pop商品编辑| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 出参新增manufacturer_id，制造商id字段，返回制造商信息  
5| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
6| 全托管商品编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
7| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
8| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
9| 海外托管/本地托管商品查询| aliexpress.local.service.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| 出参新增manufacturer_id，制造商id字段，返回制造商信息  
10| 海外托管/本地托管商品发布| aliexpress.local.service.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
11| 海外托管/本地托管商品编辑| aliexpress.local.service.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST)| 入参新增manufacturer_id，制造商id字段，支持商品关联制造商信息，传空不处理  
12| 本地pop商品查询| aliexpress.solution.product.info.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST)| 出参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段  
13| 本地pop商品发布| aliexpress.solution.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持商品关联欧盟责任人和制造商信息，传空均不处理  
14| 本地pop商品编辑| aliexpress.solution.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持商品关联欧盟责任人和制造商信息，传空均不处理  
  
  


上面提到的除本地pop外的所有接口，都会在欧盟责任人id同级再加一个制造商id,支持制造商的查询和绑定,不支持解绑

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1730253718734__yaCE.png)

  


  


  


本地pop的接口，之前不支持欧盟责任人，本次欧盟责任人和制造商一并支持，会在模型的第一级增加欧盟责任人id和制造商id字段，支持欧盟责任人和制造商的查询和绑定。欧盟责任人和其余接口旧逻辑一致，传-2支持解绑，制造商做为新能力，不支持解绑。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1730253726248__IMN9.png)

  


  


  


#### 单独开放欧盟责任人关联商品接口--（906已上线）

单独关联欧盟责任人或制造商| aliexpress.product.bind.brandmanufacturer| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.product.bind.brandmanufacturer&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.product.bind.brandmanufacturer&methodType=GET/POST)| 入参新增msr_eu_id，欧盟责任人id字段，支持单独绑定欧盟责任人，传空不处理  
---|---|---|---  
  
  


  


**欧代和制造商筛选未关联和已关联商品接口--（920已上线）**

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品搜索| aliexpress.postproduct.redefining.findproductinfolistquery| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findproductinfolistquery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findproductinfolistquery&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持欧盟责任人筛选和制造商筛选，传具体id就是关联具体id商品的筛选，传-2就是未关联商品的筛选  
  
2| 全托管商品搜索| aliexpress.choice.products.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.products.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.products.list&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持欧盟责任人筛选和制造商筛选，传具体id就是关联具体id商品的筛选，传-2就是未关联商品的筛选  
3| 海外托管/本地托管商品搜索| aliexpress.local.service.products.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持欧盟责任人筛选和制造商筛选，传具体id就是关联具体id商品的筛选，传-2就是未关联商品的筛选  
4| 本地pop商品搜索| aliexpress.solution.product.list.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.list.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.list.get&methodType=GET/POST)| 入参新增msr_eu_id欧盟责任人id字段和manufacturer_id制造商id字段，支持欧盟责任人筛选和制造商筛选，传具体id就是关联具体id商品的筛选，传-2就是未关联商品的筛选  
  
  


  


  


附件

GPSR合规-isv1期需求对外文档：<https://www.yuque.com/xinghui-acymr/zug5gc/eq609okfc8rc85z9?singleDoc#> 《GPSR合规-ISV技术方案-V1.0》
