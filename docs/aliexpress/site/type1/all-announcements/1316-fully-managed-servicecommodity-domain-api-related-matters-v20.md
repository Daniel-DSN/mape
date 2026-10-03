# Fully managed service：Commodity domain API-related matters-V2.0

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1316
- **Section**: All Announcements
- **docId**: 1316
- **Author**: 才生
- **Last modified**: 2023-07-13 10:56:05
- **Views**: 5357

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、背景

<https://www.yuque.com/xinghui-acymr/zug5gc/fogscgmz41u9w9bu?singleDoc#> 《全托管服务-商品域 API对接操作指引》

  


商家从商品发布到商品上架的流程中，商货绑定并不在强制流程里，引发的问题即商家商品上架之后，会出现由于没有商货绑定而出现的C端商品SKU无库存不可售，并且商货绑定操作复杂，商家普遍表示商货绑定环节复杂耗时。

为了简化商家的操作成本，在商品发布和编辑API透出货品的必填信息，在商品发布和编辑的同时实现货品的自动创建和绑定，提升人效。

商货融合API通过版本号的方式升级，新增version概念，只有当请求入参中version等于2的才会进行商货绑定，对于现在没传version 的请求无影响，按照原来的流程进行商货绑定。

**目前商货融合项目已经开放全量商家，请isv伙伴们尽快接入V2版本的全托管接口。V1版本的API会在9月底停用。**

  


**改造时间如果有困难，请联系我们**

  


# 二、字段变动

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1687936993053__vw7t.png)

  


# 三、API改动点：V2版本

  


1、所有API 新增入参 **version : 2,** 不填默认值是 1 走原来的链路。

2、特殊商品类型从商品级别改为sku级别，枚举 ：内电 ：274526 ， 弱磁 ： 274452

  


  


  


## 1、全托管店铺-查询单个商品详情

api path: [**aliexpress.choice.product.query**](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)

1、在SKU中新增 **9** 个字段，详情见上图。

2、特殊商品类型从商品级别改造成SKU级别。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1687937100122__r9fb.png)

  


## 2、全托管店铺-商品发布

api path: [**aliexpress.choice.product.post**](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)

改动点：

1、在SKU中新增 **6** 个字段，特殊商品类型从商品级别改造成SKU级别。

2、对于**备货类型是JIT的商品** 新增库存字段，新发品的每个sku库存数量必须大于安全库存，可以通过类目ID查询对应的安全库存阈值。

3、做货品原箱字段必填校验。

4、新发接口的**sku_code** 对应货品编码，**sc_item_bar_code** 对应货品条码，发品成功会自动创建货品并进行商货绑定。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1687937259376__4ysj.png)

  


## 3、全托管店铺-商品编辑

api path: [**aliexpress.choice.product.edit**](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)

1、在SKU中新增 **4** 个字段，特殊商品类型从商品级别改造成SKU级别。

2、编辑接口不支持编辑库存，所以没有仓库和库存字段。

3、做货品原箱必填校验。

4、编辑接口的**sc_item_code** 对应货品编码，**sc_item_bar_code** 对应货品条码，条码非禁编时可以编辑货品编码和条码

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1687937329768__WO5I.png)

  


## 4、全托管店铺-商品列表查询

api path: [**aliexpress.choice.products.list**](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21403&path=aliexpress.choice.products.list&methodType=GET/POST)

1、返回结果中 新增4个字段。

sc_item_bar_code 绑定的货品条码 

sc_item_id 绑定的货品id

bind_status 商货绑定状态

unbind_refuse_reason 货品解绑拒绝的原因

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1687937383085__Hq7h.png)

  


## 5、新增按照类目查询JIT库存规则接口 

api path:[**aliexpress.choice.product.jit.stock.rule.query**](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.jit.stock.rule.query&methodType=GET/POST)

param：

类目ID：200000367

类目：女装-短裤

param:

  

    
    
    {
        "category_id": 200000367
    }
    

result:

  

    
    
    {
        "success": true,
        "product_jit_rule_dto":
        {
            "safety_threshold": 12
        }
    }
    

##   


## 6、新增全托管jit仓库列表查询接口

api path:[**aliexpress.choice.product.warehouse.list**](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.warehouse.list&methodType=GET/POST)

param：

  

    
    
    {
      "sellerId":1111,
      "channel_seller_id": 1234,
      "channel": "AE_GLOBAL"
    }
    

result：

  

    
    
    {
        "success": true,
        "warehouse_list":
        [
            {
                "warehouse_name": "东莞JIT库存",
                "warehouse_code": "test1-JIT"
            },
            {
                "warehouse_name": "杭州JIT库存",
                "warehouse_code": "test2-JIT"
            },
            {
                "warehouse_name": "官方东莞3号仓-JIT库存",
                "warehouse_code": "test3-JIT"
            },
            {
                "warehouse_name": "官方仓-测试JIT",
                "warehouse_code": "test4-JIT"
            },
            {
                "warehouse_name": "官方仓-AET001测试JIT",
                "warehouse_code": "test5-JIT"
            }
        ]
    }
    

#   


# 四、灰度节奏：

请isv伙伴主动控制灰度节奏，9月30日之前，V1版本的请求还是可以正常调用。

  


  


  


**相关公告链接：**

全托管服务-商品域API相关事宜-V1.0：[https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1167&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=tb7umf](https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1167&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=tb7umf)

全托管服务-商品域API相关事宜-V1.2：[https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1264&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=1nfjvs](https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1264&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=1nfjvs)
