# 全托管&半托管&POP-类目支持百分比升级-ISV技术对接文档

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1752
- **Section**: All Announcements
- **docId**: 1752
- **Author**: WB855413
- **Last modified**: 2024-12-13 11:48:49
- **Views**: 7561

---

全托管&半托管&POP-类目支持百分比升级-ISV技术对接文档

---

## 中文原文

### 一、业务背景及价值

  


为应对越来越多销售目的国的海关申报信息要求，特别是针对商品关税申报的信息完整性，速卖通针对商品属性进行完善动作。例如常规海关征收关税，会根据商品HS Code（海关编码，The Harmonization System Code）对应的税率来进行计税（日本/韩国/欧盟等），而商品HS Code需要通过商品属性值进行归类，为了避免因属性不准导致计税错误，造成税率偏低或税率偏高影响买家体验，基于以上背景现平台号召ISV伙伴们能够积极进行相关开发工作，以保障商家及时能够填写类目材质属性的百分比信息。

  


**例如在ddp征税国家，若属性不准导致计税错误带来的问题：**

  1. 税率偏低：进口海关会要求补税，带来商家资损；
  2. 税率偏高：买家支付环节计税导致商品价格偏高，影响交易转化率，降低平台价格竞争力



###   


### 二、API改动点与授权

  


影响范围：POP/半托管/全托管

####   


#### 【注意事项】：

1、API预计在12月05日上线，同时开放平台发布API,ISV伙伴可以开始进行开发。

2、ISV会有一个月的兼容期可以不传百分比的信息，兼容期截止时间为2025年1月5日，兼容期间注意事项

  1. 如果商家在AE工作台上传了百分比，如果ISV提交过来不带百分比信息则会将之前WEB填写的百分比数据清空。
  2. 兼容期间结束后不传百分比商品发布则会直接报错。
  3. 如果属性是单选框可以不传百分比属性，系统会默认填充100%。



####   


#### 时间轴：

#### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/285580/1732867224584-4d0acca1-ea7c-47f1-a030-e11852058da0.jpeg)主流程：

#### ![](https://intranetproxy.alipay.com/skylark/lark/0/2024/jpeg/285580/1732851944444-fc07378f-ee76-4c45-9e0c-2691a8a3c231.jpeg)1、商品API列表

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
2| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
5| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
6| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
7| 新商品发布接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
8| 新商品编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
  
9| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
10| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，属性项里面额外增加百分比数据percent字段  
11| 编辑商品类目属性| aliexpress.postproduct.redefining.editproductcategoryattributes| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editproductcategoryattributes&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editproductcategoryattributes&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
12| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
13| 全托管编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，属性项里面额外增加百分比数据percent字段  
14| 根据发布类目id、父属性路径（可选）获取子属性信息，只返回有权限品牌| aliexpress.category.redefining.getchildattributesresultbypostcateidandpath| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0czZEnVf#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0czZEnVf#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 历史api，子属性feature新增百分比字段，表示当前属性需要填写百分比  
  
####   


#### 2、类目属性API改动

API Path: aliexpress.category.redefining.getchildattributesresultbypostcateidandpath

改动点：指定的类目属性下，会新增 feature 标记，只要有**AE_FEATURE_material_ratio** 标的属性，都在本期支持的范围内。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1734061674491__S6em.png)

  


####   


#### 3、商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.choice.product.query| 全托管店铺-查询单个商品详情  
  
  


出参的aeop_ae_product_propertys属性项中新增字段percent表示当前属性值的百分比数值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1734061683565__g5sJ.png)

####   


#### 4、商品发布编辑相关接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
aliexpress.postproduct.redefining.editproductcategoryattributes  
aliexpress.choice.product.post  
aliexpress.choice.product.edit  
  
  


入参的aeop_ae_product_propertys字段新增percent字段表示当前属性的百分比数值

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1734061692040__tNgc.png)

  


  


**0105后isv未升级的影响** ：如果当前属性配置了必须传百分比，在兼容期过后还不传，则接口会直接报错。

###   


###   


三、卖家工作台测试

  


﻿﻿测试类目：Automobiles, Parts & Accessories(汽车及零配件)(34) > Exterior Accessories(车外饰/防护)(200003427) > Sunshades(遮阳挡)(200095157) > Windshield Sunshades(前档遮阳挡)(200095158)

测试属性：材质（10）

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1734061711188__4JYF.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1734061718111__kdek.png)

  


  


###   


### 四、问题咨询渠道

####   


#### 1、开放平台工单

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1734061724658__IwIh.png)

####   


#### 2、钉钉交流群

**钉钉群号：100015012885**
