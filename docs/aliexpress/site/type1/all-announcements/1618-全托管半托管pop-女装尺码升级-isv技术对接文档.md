# 全托管&半托管&POP-女装尺码升级-ISV技术对接文档

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1618
- **Section**: All Announcements
- **docId**: 1618
- **Author**: WB01355117
- **Last modified**: 2025-06-26 18:32:40
- **Views**: 10613

---

全托管&半托管&POP-女装尺码升级-ISV技术对接文档

---

## 中文原文

# 一、业务背景及价值

  


为了进一步提升买家体验，同时也为了给商家带来更多生意增量，现平台计划对女装类目尺码表做全面升级。

本次女装尺码表升级一方面方便买家选择合适的尺码，另一方面也降低因尺码不完整不准确给商家带来的退货损失。

基于以上背景现平台号召ISV伙伴们能够积极进行相关开发工作，以保障商家及时使用到ERP的批量尺码处理功能。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063086948__1FrK.png)

  


#   


#   


二、API改动点与授权

###   


### 【注意】：

  


**1、API节奏**

预计在4月11日上线，现阶段您可以根据本文档进行系统框架设计以及测试账号申请等其他相关准备工作。

  


**2、 卖家工作台节奏**

预计411开始灰测，510之后大批量商家灰测，预计516全量商家灰测完成，531上午10点接口全量切换新尺码模版能力。

灰测时会对104个女装的叶子类目逐步进行放量测试。卖家工作台灰度期间新接口（判断是否新尺码）返回true，不进行新发商品使用新尺码模板的管控，允许使用旧模板新发商品。

需要ISV伙伴们需要针对接口（aliexpress.offer.redefining.supportnewsizechartlist）返回true开放新尺码表能力，否则会导致较大差异。

  


**3、商家类目开放节奏**

426女装大类下泳装相关类目集，507女上装相关的类目集，510全量类目开放。

平台侧技术同学会在此文档及钉群告知ISV伙伴即将灰测的类目是哪些（单件&套装），方便大家进行测试。

  


**4、ISV伙伴识别是否开放女装新尺码能力的接口：** aliexpress.offer.redefining.supportnewsizechartlist，入参：商家+类目，判断是否新版能力

  


**5、注意**

**平台全面开启新版尺码表能力时间点：2024年5月31日上午10点**

### 新发新尺码表商品和存量商品编辑切换到新版尺码表场景需要注意点：“尺寸”属性的属性值只能使用平台小二配置的新版尺寸属性值（获取类目属性接口返回的Size属性下value_tags中key=size_model_value，value=standard || onesize），且新版尺寸属性值不能使用自定义名称。平台开启新发必须使用新版尺码表，**原草稿箱商品只能使用新版尺码表，且不能切回老版。531全面开放后，若未做该部分改造，将存在发品报错、无法使用非标准尺码值和老版尺码表发品风险。**

###   


主流程：

## ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063130771__EokV.png)

  


  


1、商品API列表

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
  
2| pop商品发布| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
3| pop商品编辑| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
5| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
6| 全托管商品编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
7| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
8| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，新增女装尺码模版id列表字段  
9| 查询是否支持新版女装尺码模版能力接口| aliexpress.offer.redefining.supportnewsizechartlist| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.redefining.supportnewsizechartlist&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.redefining.supportnewsizechartlist&methodType=GET/POST)| 新增api，入参为卖家id和类目id，查询该卖家下该类目是否支持新版传尺码模版能力  
10| 查询类目属性和属性值接口| aliexpress.category.redefining.getchildattributesresultbypostcateidandpath| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 历史api，针对尺码属性的属性值value_tags（类型是map）字段中新增key=size_model_value，value=standard(常规) 或者 onesize（均码）![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063651913__NUBz.png)  
11| 修改商品所引用的尺码模板| aliexpress.postproduct.redefining.setsizechart| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.setsizechart&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.setsizechart&methodType=GET/POST)| 历史api，新增女装尺码模版id列表字段  
12| 根据类目id获得适用的尺码表信息列表（不推荐使用）| aliexpress.postproduct.redefining.getsizechartinfobycategoryid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobycategoryid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobycategoryid&methodType=GET/POST)| 历史api,新增新尺码类型标识  
13| 获取叶子类目下尺码模版列表| aliexpress.offer.redefining.getsizetemplatesbycategoryid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.getsizetemplatesbycategoryid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.getsizetemplatesbycategoryid&methodType=GET/POST)| 历史api，新增新尺码类型标识  
14| 根据尺码大类和尺码小类查询可用的新版尺码模版| aliexpress.postproduct.redefining.getsizechartinfobytype| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobytype&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobytype&methodType=GET/POST)| 新增api，入参为尺码大类和尺码小类，支持卖家根据尺码模版类型来查询可用尺码模版  
  
###   


###   


商品查询相关接口

  


出参增加尺码模版id列表字段sizechart_id_list，用来回显商品上多个女装尺码模版id

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063276580__n54T.png)

  


  


  


###   


### 商品发布编辑相关接口

  


入参增加尺码模版id列表字段sizechart_id_list，用来关联商品上多个女装尺码模版id

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063309961__adgx.png)

  


###   


###   


  


**查询类目属性和属性值接口**

  


**API路径** ：aliexpress.category.redefining.getchildattributesresultbypostcateidandpath

  


**改动点：** 返回值的value_tags（类型是map）字段中新增key=size_model_value，value=standard || onesize

如果存在这个key，表明当前的CPV走的是新尺码模型

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063336360__XSX8.png)

  


###   


###   


  


查询是否支持女装尺码模版id列表接口

  


查询卖家，当前类目下是否支持尺码模版id列表，若支持，则尺码模版id列表用新字段进行交互，若不支持，则仍然按照历史的单个尺码模版id进行交互

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063367216__Cpq3.png)

  


是否支持新版尺码模版列表是根据卖家和类目来的，如果支持，就返回类目上的尺码大类和小类，如果卖家或类目不支持，则不返回数据

  


###   


###   


根据尺码大类和尺码小类查询可用尺码模版接口

  


通过查询是否支持女装尺码模版id列表接口可以获取到类目对应支持的新版尺码大类和尺码小类，然后该接口就可以通过大类和小类来获取到卖家可用的尺码模版，以此来告知卖家对应类目可以使用哪些新版尺码模版。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063397103__Fo4z.png)

  


  


###   


###   


修改商品尺码模版接口

  


入参增加尺码模版id列表字段sizechart_id_list，用来关联商品上多个女装尺码模版id

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063419351__JEGj.png)

  


###   


### 查询尺码模版列表接口

  


出参增加新版模版标识is_new,代表该模版是否是新版的模版

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063456723__3zEd.png)

  


尺码模版子模版类型，例如WOMENS_BOTTOMS。

枚举解释：

WOMENS_BOTTOMS("女式下装"), WOMENS_SWIMWEAR("女式泳装"), WOMENS_OUTERWEAR("女士外套"), WOMENS_JUMPSUITS("女士连体裤"), WOMENS_BODAYSUITS("女士紧身衣"), WOMENS_SKIRTS("女士短裙"), WOMENS_TOPS("女上装"), DRESSES("连衣裙"), PLUS_SIZE_WOMENS_BOTTOMS("大码-女式下装"), PLUS_SIZE_WOMENS_SWIMWEAR("大码-女式泳装"), PLUS_SIZE_WOMENS_OUTERWAER("大码-女士外套"), PLUS_SIZE_WOMENS_JUMPSUITS("大码-女士连体裤"), PLUS_SIZE_WOMENS_BODAYSUITS("大码-女士紧身衣"), PLUS_SIZE_WOMENS_SKIRTS("大码-女士短裙"), PLUS_SIZE_WOMENS_TOPS("大码-女上装"), PLUS_SIZE_DRESSES("大码-连衣裙");

数据量：存在新版is_new=true的数据场景，返回数据量会大于20条。

#   


  


  


四、问题咨询渠道

##   


## 1、开放平台工单

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1715063481052__1rAT.png)

##   


## 2、钉钉交流群

  


**入群请备注“姓名+APPKEY+手机号” 。**

“AE-开发者官方群-商用2群”群的钉钉群号： 70575005520

“AE-开发者官方群-商家自研群”群的钉钉群号： 118400005298
