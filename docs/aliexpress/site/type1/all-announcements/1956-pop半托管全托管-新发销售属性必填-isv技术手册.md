# POP&半托管&全托管-新发销售属性必填-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1956
- **Section**: All Announcements
- **docId**: 1956
- **Author**: WB607948
- **Last modified**: 2025-10-22 11:21:56
- **Views**: 5779

---

1、业务背景和价值

为优化购物体验并提升商家经营效率，平台将对重点类目实施运营升级，助力商家精准化管理。升级后，买家可更精准选择尺码，同时减少因尺码问题导致的退换货纠纷，降低商家成本。为此，平台呼吁ISV伙伴能够积极进行相关开发工作，以保障商家及时使用到ERP新发销售属性必填功能。

# 2、时间节奏

2.1、项目范围：全托管、半托管和POP

2.2、类目范围：男装、内衣、男女鞋、运动鞋服

2.3、卖家工作台上线时间：8.13测试，8.18正式上线

2.4、ISV灰测逻辑：允许ISV自由测试，平台限定9.25前必须完成改造（一般是API上线后的第30天），否则到期就报错或者功能阻断

  1. **开始改造时间8/18，****ISV伙伴的新发场景需要****最晚9/25完成改造否则新发报错 。**
  2. **9/25前商家仍可以使用不必填选择尺码属性项新发品，但是改造完成后商家一定需要必填尺码属性项才可以发品**
  3. **之前的存量商品不受影响**



2.5、API上线时间（ISV可以正式调用的时间）：已上线

2.5、新发必填涉及叶子类目，清单如下：

[📎新发必填类目.xls](https://www.yuque.com/attachments/yuque/0/2025/xls/45416151/1755509688680-3a563116-8036-45be-a38c-9cef8fc8b2b3.xls)

# 3、API及改动点

## 3.1业务流程图

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_01_1755681753305__eqN2.png)

## 3.2API描述

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 查询类目属性和属性值接口| aliexpress.category.redefining.getchildattributesresultbypostcateidandpath| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.9e243b53dVHile#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| 销售属性增加新发必填标识，feature存在AE_FEATURE_newitem_cp_required 标代表新发必填  
2| pop商品发布新| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 新增新发必填销售属性校验  
3| pop商品发布老| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 新增新发必填销售属性校验  
4| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 新增新发必填销售属性校验  
5| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 新增新发必填销售属性校验  
  
### 查询类目属性和属性值接口

获取类目属性的接口，销售属性的feature存在AE_FEATURE_newitem_cp_required标，则代表该销售属性在新发场景下必填。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_02_1755681767194__GG8p.png)

### 商品新发接口

如果销售属性存在新发必填标识，则在商品新发接口会对这些销售属性进行必填校验,未填写则进行报错拦截。

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_03_1755681784119__vhcs.png)
