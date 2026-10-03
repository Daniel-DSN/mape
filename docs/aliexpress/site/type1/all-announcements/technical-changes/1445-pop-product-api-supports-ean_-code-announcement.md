# pop product API supports ean_ Code Announcement

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1445
- **Section**: All Announcements / Technical Changes
- **docId**: 1445
- **Author**: WB01355117
- **Last modified**: 2025-06-16 14:23:28
- **Views**: 6261

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、业务背景及价值

  


速卖通在商品发布及商品管理板块，已上线EAN code绑定功能，提交即可获取千万级比价网流量；【EAN-CODE（European Article Number Code）】是一种国际通用商品条码，标准为8位或者13位数据编码。提供EAN code现可获取联盟营销最大导购站点千万级比价网流量，属于单品推广类渠道，转化率高、流量精准。

更多详情可见：[web后台通知详情](https://csp.aliexpress.com/apps/message/detail/v1?msgId=6612505278951539133&language=zh_CN&gmtCreate=1698375490000&categoryId=1017&subCategoryId=3&spm=5261.26073472)

  


# 二、API改动点

  


### 涉及接口：

1、[aliexpress.offer.product.post](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)

2、[aliexpress.offer.product.edit](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)

3、[aliexpress.offer.product.query](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)

4、[aliexpress.postproduct.redefining.postaeproduct](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)

5、[aliexpress.postproduct.redefining.editaeproduct](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)

6、[aliexpress.postproduct.redefining.findaeproductbyid](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6QKOOa9#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)

  


改动点：对于支持ean_code的类目，上述所涉及的接口入参/出参中，商品模型sku信息下支持ean_code字段的设置与获取。（下面截图以aliexpress.offer.product.post接口为例）

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1699414369710-844bc8e1-3416-482c-a3df-11724940c43f.png)

  


  


# 三、其他说明

  


目前ean_code只有指定类目支持使用，支持类目明细见：[支持ean_code类目明细表](https://www.yuque.com/froggenzhaoyao/sc3i0g/kg8dgc4dpabihfho?singleDoc#KRss)

  


  


# 四、问题咨询

  


### 1、开放平台工单

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/21756395/1699414759711-67306ad1-e2e5-467d-847b-bdb74723d4c3.png)

### 2、钉钉交流群

入群请备注“姓名+APPKEY+手机号” 。

“AE-开发者官方群-商用2群”群的钉钉群号： 70575005520

“AE-开发者官方群-商家自研群”群的钉钉群号： 118400005298
