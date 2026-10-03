# POP&半托管&全托管-尺码升级切换（内衣/男装）+ 新旧尺码（内衣）-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1949
- **Section**: All Announcements
- **docId**: 1949
- **Author**: WB607948
- **Last modified**: 2025-10-22 11:25:56
- **Views**: 7274

---

# 1、业务背景和价值

### 1.1、业务背景

为了进一步提升买家体验，同时也为了给商家带来更多生意增量，现平台计划对部分类目做全面升级，以便商家可以分国家精细化运营。本次部分类目升级一方面方便买家选择合适的尺码，另一方面也降低因尺码不完整不准确给商家带来的退货损失。基于以上背景现平台号召ISV伙伴们能够积极进行相关开发工作，以保障商家及时使用到ERP的批量尺码处理功能。

## 新版尺码模板升级：

涉及类目：内衣/男装

## 新旧尺码属性值切换：

涉及类目：文胸套装,文胸(不要发布哺乳/情趣文胸),无钢圈文胸

  1. POP模式新发品正常，存量品需要商家同时取消勾选US SIZE下的SKU属性值（如2、4、6、8…），并勾选标准SIZE的SKU（S、M、L…），否则商品会出现2-S、4-M的SKU组合



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1753684128947__fxyc.png)

# 2、时间节奏

## 2.1新版尺码模版升级

1、项目范围（类目）全托管+POP+半托管

2、类目范围：男装、内衣

3、卖家工作台上线时间：7/22-7/31期间逐步放量

4、ISV灰测时间：

  1. 新发品使用新版尺码模板发品，编辑品可选择切换使用新版尺码模板发品
  2. **开始改造时间7/22，****ISV伙伴需要7/31后开始灰测，新发场景需要****最晚8/31完成改造否则新发报错 。**
  3. **831前商家仍可以使用旧尺码模板新发品，但是编辑场景****一旦切换新版无法切回旧版，不强制升级**
  4. **存量商品不强制升级仍可使旧尺码模板发品**



5、API上线时间：已上线

## 2.2新旧尺码属性值切换

1、项目范围：全托管+POP+半托管+海外托管

2、类目范围：文胸套装,文胸(不要发布哺乳/情趣文胸),无钢圈文胸

3、卖家工作台上线时间：灰测开始时间：7/15，灰测结束时间：8/15

4、ISV灰测时间：**开始改造时间7/22，最晚一定要在8/31完成改造否则新发品和编辑品时报错**

5、API上线时间：已上线

叶子类目ID| 类目名称| 类目类型| 业务模式| 功能开始灰测时间（卖家工作台和ISV两个端同时生效）| 灰测结束时间  
---|---|---|---|---|---  
202223431| 内衣测试| 测试类目|   
POP，半托管，全托管，海外托管| 已完成| 已完成  
201174704| 无钢圈文胸| 正式类目| 7/21| 7/23  
127474079| 文胸(不要发布哺乳/情趣文胸)| 正式类目| 7/28| 7/30  
  
# 3、API及改动点

## 内衣/男装类目尺码升级支持

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
  
2| pop商品发布| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
3| pop商品编辑| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
4| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
5| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
6| 全托管商品编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
7| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
8| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| isv接口无改动，内衣/男装类目灰度商品支持尺码模版id列表字段  
9| 查询是否支持新版尺码模版能力接口| aliexpress.offer.redefining.supportnewsizechartlist| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.supportnewsizechartlist&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.supportnewsizechartlist&methodType=GET/POST)| isv接口无改动，文档更新，查询该卖家下内衣/男装类目是否支持新版尺码模版能力  
10| 查询类目属性和属性值接口| aliexpress.category.redefining.getchildattributesresultbypostcateidandpath| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 历史api，针对尺码属性的属性值value_tags（类型是map）字段中key=size_model_value，value=standard(常规) 或者 onesize（均码），透出新版尺码分组![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询类目属性_1753684889941__fb3W.png)  
11| 修改商品所引用的尺码模板| aliexpress.postproduct.redefining.setsizechart| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.setsizechart&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.setsizechart&methodType=GET/POST)| isv接口无改动，文档更新，内衣/男装类目灰度商品支持尺码模版id列表字段  
12| 根据类目id获得适用的尺码表信息列表（不推荐使用）| aliexpress.postproduct.redefining.getsizechartinfobycategoryid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobycategoryid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobycategoryid&methodType=GET/POST)| isv接口无改动，文档更新，支持查询内衣/男装新版尺码模版数据  
13| 获取叶子类目下尺码模版列表| aliexpress.offer.redefining.getsizetemplatesbycategoryid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.getsizetemplatesbycategoryid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.redefining.getsizetemplatesbycategoryid&methodType=GET/POST)| isv接口无改动，文档更新，支持查询内衣/男装新版尺码模版数据  
14| 根据尺码大类和尺码小类获取对应尺码模版| aliexpress.postproduct.redefining.getsizechartinfobytype| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobytype&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.getsizechartinfobytype&methodType=GET/POST)| isv接口无改动，文档更新，支持查询内衣/男装尺码模版数据  
  
  


### 商品查询相关接口

内衣/男装类目, 新版尺码模版id返回在sizechart_id_list字段里, 旧版尺码模版id仍然在sizechart_id字段

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1753684148833__qRJD.png)

  


### 商品发布编辑相关接口

内衣/男装类目新版尺码模版id的绑定通过sizechart_id_list参数实现，旧版尺码模版绑定仍然使用sizechart_id

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1753684436006__SFBL.png)

  


### **查询类目属性和属性值接口**

返回值的value_tags（类型是map）字段中存在key=size_model_value，value=standard || onesize等数据,代表当前的CPV走的是新尺码模型，value值就是这个属性值对应的尺码分组，新版尺码场景下，多个尺寸属性值需要为同一个尺码分组才行，否则会报错。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1753684447563__UDEv.png)

  


### 查询是否支持新版尺码模版能力接口

查询当前卖家在输入的类目下是否支持新版尺码模版，本次内衣/男装类目会逐步支持，根据卖家和类目来判断的，如果支持，就返回类目上的尺码大类和小类，如果卖家或类目不支持，则不返回数据。

后续文档会补充对应类目的尺码模版大类和尺码模版小类数据。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5-是否支持新版尺码模版_1753684474209__oPsP.png)

  


  


### 根据尺码大类和尺码小类查询可用尺码模版接口

通过查询是否支持新版尺码模版能力接口可以获取到类目对应支持的新版尺码大类和尺码小类，然后该接口就可以通过大类和小类来获取到卖家可用的尺码模版，以此来告知卖家对应类目可以使用哪些新版尺码模版。

本次内衣/男装类目会逐步支持，后续文档会补充对应类目的尺码模版大类和尺码模版小类数据。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6-根据尺码大类和尺码小雷_1753684488939__cmsv.png)

  


  


### 修改商品尺码模版接口

单独修改商品的尺码模版接口，若商品已支持新版尺码模版，则可用sizechart_id_list来实现新版尺码模版的绑定，本次内衣/男装类目会逐步支持。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1753684513472__gwri.png)

  


### 查询尺码模版列表接口

会根据类目id返回可用的尺码模版列表，本次内衣/男装类目会逐步支持，新创建的新版尺码模版会在列表里展示并标识出来。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_查询尺码列表_1753685013697__ADRI.png)

  


## 新旧尺寸区分

新版尺码升级需要搭配标准尺寸使用，目前很多类目使用的仍然是非标准尺寸，无法使用新版尺码模版。因此对应类目需要添加标准尺寸（即新尺寸销售属性）来支持尺码升级，同时尺码升级后的商品不支持再使用原先的非标准尺寸（即旧尺寸销售属性）。

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| 查询类目属性和属性值接口| aliexpress.category.redefining.getchildattributesresultbypostcateidandpath| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 历史api，查询类目销售属性，销售属性增加新旧尺寸标识![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_小图2_1753685087734__DxfK.png)存在feature: AE_FEATURE_Size_chart_version，value: new_size代表新尺寸销售属性，value: old_size代表旧尺寸销售属性  
2| 新旧尺寸属性支持查询接口| aliexpress.offer.redefining.supportsizeprop| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.redefining.supportsizeprop&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.redefining.supportsizeprop&methodType=GET/POST)| 新api, 当销售属性存在新旧尺寸时，调该接口可明确获取当前卖家当前类目和商品支持新尺寸还是旧尺寸  
  
  


### 查询类目属性和属性值接口

查询类目的销售属性接口，属性的feature上返回AE_FEATURE_Size_chart_version，value是new_size代表新尺寸销售属性，value是old_size代表旧尺寸销售属性。

如果不存在该feature则维持原逻辑，无本次改动。存在该feature才说明有新旧尺寸之分，再看用新尺寸还是旧尺寸。

新旧尺寸一定是同时存在的，如果发现仅存在新尺寸或仅存在旧尺寸的情况，则表明平台侧配置有问题，可联系反馈。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_8_1753684672114__RzKG.png)

  


  


### 新旧尺寸属性支持查询

新发场景传类目id，编辑场景传类目id+商品id，查询是否支持新旧尺寸，支持新尺寸用新尺寸销售属性，支持旧属性用旧尺寸销售属性。

可能存在同时支持新旧尺寸的场景，相当于新旧尺寸销售属性可以二者选其一使用，不能两者同时用，用旧尺寸和历史发品编辑场景一致，用新尺寸代表该商品进行尺码升级。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_9-新旧尺寸属性支持查询_1753684694126__YsNA.png)

  


### 新旧尺寸使用流程

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_大图1_1753685220888__ySYM.png)

  


### 新旧尺寸判断逻辑

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_大图2_1753685234113__NtlQ.png)

  


###   


#
