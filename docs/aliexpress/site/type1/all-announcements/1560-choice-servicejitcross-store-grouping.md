# Choice Service——JIT——Cross Store Grouping

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1560
- **Section**: All Announcements
- **docId**: 1560
- **Author**: WB01355117
- **Last modified**: 2025-06-26 18:32:07
- **Views**: 10521

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 半托管-JIT-跨店铺组包

#   


# 一、业务背景及价值

目前POP商家升级到半托管后，使用JIT模式发货时无法像POP一样跨店铺发货，此时商家需要花费较多精力处理打单发货事宜。

并且因为无法跨店铺组包，商家给到物流商的包裹需要根据店铺隔开，每个店铺一个包裹，商家需多支付额外的自寄挂号费用，物流成本增加。

为了降低商家发货费力度以及物流成本，平台侧对跨店铺组包功能进行开放，ISV伙伴们可以根据商家实际需求进行跨店铺组包相关功能的开发。

#   


# 二、API及ISV伙伴行动点

  


### **注意：预计在 2月2日 ISV伙伴们可以进行相关改造，在此之前可以做准备工作，例如画原型~**

  


### **OpenApi接口**

本次协议无变更

https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.createPickupOrder&methodType=GET/POST

#### ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1706519527950__PQpu.png)

####   


## ISV调整

appkey，appSecret:

传主店铺或者子店铺对应的密钥（建议统一使用主店铺的密钥）

order_no_list:

可以传入其他店铺的PO单号，AE可以创建出揽收单，不会报错（且PO单的店铺必须是主子店铺关系，且该PO的店铺和appKey所对应的店铺均有相同的ISV授权）

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1706519628564__HqFQ.png)

可以传入500个PO单，超过则会报错

#   


# 三、卖家测试账号申请流程及使用规范

无法进行线上数据测试，需要实包验证，请ISV做好灰度策略 

#   


# 四、ISV如何识别主子店铺关系

如果商家没有绑定店铺关系，可以引导商家在全球速卖通卖家工作台首页-物流-供应链协作平台进行关系绑定

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1706519656438__0DOC.png)

#   


# 五、问题咨询渠道

## 1、开放平台工单

开放平台链接：https://open.aliexpress.com/?spm=a2o9m.11193494.0.0.4a452b90MXgVZI

工单提交路径：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1706519666173__4R1U.png)

## 2、官方钉群（仅限开放平台入驻审核通过的开发者）

“AE-开发者官方群-商用2群”群的钉钉群号： 70575005520

“AE-开发者官方群-商家自研群”群的钉钉群号： 118400005298

  


  


# 六、FAQ

  


1、请问跨店组包小包最大放开到500个，是自寄、自送和上门揽收这三种方式都放开了吗？

答：只有上门揽。

2、跨店铺组包支持全托管吗？

答：目前只支持半托管。

3、不同的店铺绑定时，是不是要选择同一个店铺作为主店铺才能组包？

答：是的，且这些店铺都需要isv授权。

4、绑定的时候，有提示如果当前店铺有在仓库存，不要操作绑定，这个有什么影响？

答：如果商家有使用过pop优选仓，但是仓库还有库存。这里如果绑定，会对子店铺的库存产生影响，子店铺库存会消失，共享主店铺库存。

5、不同营业执照开的店铺能不能绑到一个主店铺里面？

答：可以。

6、每个店铺都是不同的主店铺么？绑定主店铺的时候，店铺要选择哪个呢？

答：绑定的时候，店铺商家是可选哪个是主店铺，哪个是子店铺的。然后绑定的时候是子店铺绑定到主店铺上。

7、主子店铺关联后，主店铺能用子店铺的货，子店铺能用主店铺的货对吗？

答：不对，目前对半托管的应用场景仅在JIT发货单可以跨店铺创建揽收单。主店铺可以发子店铺的JIT订单，子店铺不可以发主店铺的JIT订单。

8、主子店铺之间可以共享库存吗？

答：暂时不支持共享库存。

9、主子店铺是怎么关联的呢？

答：您可以进入店铺后台→物流→供应链协作平台→多店铺管理 进行关联。

10、海外仓多店铺管理这里怎么解绑主子店铺呀？

答：暂不支持。

11、商品入库优仓是在A店操作的，现在有了B店，绑定主子店铺的时候，把B店设置成主店铺了，这个会对优仓发货有影响吗？

­答：会的，A店作为子店铺的时候，A店的优选仓库存可能会不可销售，如果您有优选仓的实仓库存，请不要绑定到别的店铺成为子店铺，因为绑定之后，作为子店铺的原有优选仓库存将不售，因为A店铺的所有POP商品的商货绑定会被解绑（不会影响半托管的商货绑定）。
