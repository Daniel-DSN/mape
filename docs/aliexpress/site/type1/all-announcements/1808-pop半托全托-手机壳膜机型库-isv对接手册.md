# POP&半托&全托-手机壳膜机型库-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1808
- **Section**: All Announcements
- **docId**: 1808
- **Author**: WB607948
- **Last modified**: 2026-01-23 12:54:15
- **Views**: 12584

---

# 一、业务背景及价值

手机配件是强机型适配相关的类目，**长时间以来由于AE后台商品属性能力限制，出现商家商品利用别的属性混发、乱发、错挂等各种情况** ，导致各项数据失真。以往商家错发适配机型在color（颜色）下，导致后续全部属性错乱，消费者提交的货不对板纠纷导致商家产生资损。

  


# 二、时间节奏

1、项目范围：全托，半托，POP

2、卖家工作台上线时间：2025.1.17

3、灰测起止时间：2025.1.17-2025.2.17

4、API上线时间（ISV可以正式调用的时间）：2025.2.26

5、ISV不改造对商家的具体影响：

  1. **商家发品无法使用最新销售属性**
  2. **0417禁发标上线后ISV 后台将无可用属性**



6、其他注意事项，如有请补充：

**禁发标生效后：**

存量商品：不影响正常修改，展示旧版本属性，pop/半托可支持调整为新版销售属性，全托禁止调整

新发商品：旧版本属性不展示，仅可使用新版销售属性

7、最新改动

**2026.1.22 新增适配类目范围：详情见（3.2支持的AE类目）中标红的新增类目描述**

  


#  三、API改动点与授

## 3.1API列表

### 3.1.1商品发布相关API

序号| API名称| API路径| URL| 改动点| API类型| 业务模式  
---|---|---|---|---|---|---  
1| 发布产品信息| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 发布| pop  
2| 修改编辑商品信息| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 编辑  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 增加手机机型级联销售属性出参增加手机机型sku图片出参| 查询  
4| 商品发布新接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 发布  
5| 商品新的编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 编辑  
6| 商品查询新接口| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 增加手机机型级联销售属性出参增加手机机型sku图片出参| 查询  
7| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 增加手机机型级联销售属性出参增加手机机型sku图片出参| 查询  
8| 全托管店铺-商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 发布| 全托管  
9| 全托管店铺-商品编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 编辑  
10| 全托管店铺-查询单个商品详情| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 增加手机机型级联销售属性出参增加手机机型sku图片出参| 查询  
11| 半托管一阶段新发| aliexpress.offer.pop.choice.draft.post| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 发布| 半托管  
12| 半托管一阶段草稿编辑| aliexpress.draft.product.edit| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 增加手机机型级联销售属性入参增加手机机型sku图片入参| 编辑  
  
###   


### 3.1.2类目级联关系属性查询相关API

序号| API名称| API路径| URL| 改动点| 业务模式  
---|---|---|---|---|---  
1| 查询类目下级联关系属性| aliexpress.category.redefining.queryCascadeProperties  
| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cDkl0iZ#/api?cid=20897&path=aliexpress.category.redefining.queryCascadeProperties&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cDkl0iZ#/api?cid=20897&path=aliexpress.category.redefining.queryCascadeProperties&methodType=GET/POST)| 新增查询级联关系的api（数据量较大）| 跨境所有业务模式  
  
##   


## 3.2支持的AE类目

**注意：本次新增的适用手机机型级联销售属性在如下类目开放，其他类目使用级联销售属性发品系统会返回固定的错误码。标红为新增适配类目，黑色为已适配类目**

一级类目id| 叶子类目id| 叶子类目名称（英文）| 叶子类目名称（中文）| 状态  
---|---|---|---|---  
202192403| 200002107| Screen Protectors| 手机屏保膜| 已适配  
202192403| 201384423| Mobile Phone Boxes| 手机包装盒| 已适配  
202192403| 380230| Mobile Phone Cases & Covers| 手机包/手机壳| 已适配  
202192403| 202228405| Carbon Fiber&Special Material Phone Case| 凯芙拉&新材质手机壳| 新增时间 0622  
202192403| 202228406| Frameless Phone Case| 背贴无边手机壳| 新增时间 0622  
202192403| 202228603| Custom Phone Case| 定制手机壳| 新增时间 0622  
202192403| 202228604| Leather & Card Holder Phone Case| 皮质&卡包手机壳| 新增时间 0622  
202192403| 202229004| Stand Phone Case| 支架手机壳| 新增时间 0622  
202192403| 202229005| Magnetic Phone Case| 磁吸手机壳| 新增时间 0622  
202192403| 202229203| Frame Phone Case| 边框手机壳| 新增时间 0622  
202192403| 202229204| E-ink&Tech Phone Case| 墨水屏&高科技手机壳| 新增时间 0622  
202192403| 202229205| Cooling Phone Case| 散热手机壳| 新增时间 0622  
202192403| 202229206| Liquid Phone Case| 液体手机壳| 新增时间 0622  
202192403| 202229207| Mirror Phone Case| 镜面手机壳| 新增时间 0622  
202192403| 202229401| Glow-in-the-Dark Phone Case| 夜光手机壳| 新增时间 0622  
202192403| 202229402| Lanyard & Charm Phone Case| 挂绳&挂饰手机壳| 新增时间 0622  
202192403| 202229403| Painted Phone Case| 彩绘手机壳| 新增时间 0622  
202192403| 202229601| Plush Phone Case| 毛绒手机壳| 新增时间 0622  
202192403| 200001628| Armbands| 臂带| 新增时间 0123  
202192403| 201202405| Protective Case Kits| 保护壳类套装| 新增时间 0123  
202192403| 202229013| Mobile Phone Time Lock Box| 手机定时盒| 新增时间 0123  
202192403| 380230| Basic Phone Case| 基础手机壳| 新增时间 0123  
202192403| 201384423| Mobile Phone Boxes| 手机包装盒| 新增时间 0123  
202192403| 202229003| Phone Bag| 手机包| 新增时间 0123  
202192403| 202227610| Mobile Phone Waterproof Pouch & Box| 手机防水袋/防水盒| 新增时间 0123  
  
##   


## 3.3详细API改动

### 3.3.1新增获取类目级联属性API

上述2.1.2节的第1号API：aliexpress.category.redefining.queryCascadeProperties

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1744266696459__iY5c.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1744266703588__aMEE.png)

  


### 3.3.2全托管/半托管/pop相关商品发布编辑API

  


**涉及到的API为上述表格中的第1、2、4、5、8、9、11、12号**

（1）SKU销售属性维度新增级联属性的父属性id、父属性值id入参

  1. parent_property_id：父属性id parent_value_id：父属性值id
  2. 注意事项：
  3. 父属性id和父属性值id必须是和手机机型级联属性配对使用，其他属性不能传这两个字段
  4. 在使用手机型号机级联属性的时候，必须要传父属性id和父属性值id，且级联关系要正确
  5. 父属性、属性值id和子属性子属性值的关系可以通过上述2.1.2节的第1号API接口查到



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1744266755752__RsQ4.png)

  


（2）新增手机机型sku图的入参 mobile_model_sku_image

  1. 注意事项：
  2. 手机机型sku图，仅对选择了手机机型的sku生效
  3. 注意需要传入Aliexpress域内图片的URL，如果是域外的图片链接会报错
  4. ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1744266781260__4LPs.png)



  


  


### 3.3.3全托管/半托管/pop相关商品查询API

  


**涉及到的API为上述表格中的第3、6、7、10号**

（1）SKU销售属性维度返回 parent_property_id：父属性id、parent_value_id：父属性值id

  1. 注意事项：
  2. 父属性、属性值id和子属性子属性值的关系可以通过上述2.1.2节的第1号API接口查到



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1744266832963__ukrE.png)

（2）SKU维度返回手机机型图片 mobile_model_sku_image

# ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1744266843976__Kw4O.png)

#
