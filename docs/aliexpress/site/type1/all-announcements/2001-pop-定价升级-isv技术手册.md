# POP-定价升级-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2001
- **Section**: All Announcements
- **docId**: 2001
- **Author**: WB607948
- **Last modified**: 2026-03-03 14:22:17
- **Views**: 7445

---

# 一、业务背景和价值

物流属性作为商品发布重要的商品信息，件重尺信息主要用于商品运费价格测算，以下3部分价值：

（1）平台需要对件重尺商品属性进行升级，从item维度填写细化到SKU纬度，从原来无序缺失变为有序完整；

（2）基于消费者的体验，升级运费线路的推荐，从原来一堆无序的线路选择走向成本最低，时效最快，体验最优的3-4条线路推荐，提升消费者感知；

（3）POP价格逐步从商家已确认价格的诊断走向商家发品价格推荐的前置优化。

# 二、时间节奏

2026/02/03变更宣导：

  1. **变更事项** ：商品接口特殊商品类型字段（special_product_type_list）新增枚举。
  2. **枚举类型** ：274442:强磁、2025105:特敏、2025104:外电 、2025103:普货 
  3. **发布时间** ：预计2026/02/05发布
  4. **变更范围** ：新增枚举仅支持POP商品，不支持半托管商品



1、项目范围：跨境POP、包含新发、存量编辑

2、卖家工作台上线时间：9/2上线灰测节奏

  1. 9/2：web端产品上线，内测商家灰度中
  2. 12/23：全覆盖（如有变更会提前同步ISV伙伴），**在此时间时间节点前ISV伙伴可以提供测试账号给到平台进行加白，便于功能测试。**



3、API上线时间（ISV可以正式调用的时间）：9/11上线 

  1. 12/30：最晚于12/30开始对sku件重尺进行强校验，12/23-12/30期间所有商家可自由测试，无需单独加白。
  2. 2026/2/5:特殊商品类型新增枚举,本次新增枚举仅支持pop商品，不支持半托管商品。



4、其他注意事项：

  1. 整体流程没有发生任何变化，SKU维度新增了件重尺字段，老的商品维度物流尺寸、自定义计重也需要传。
  2. 半托管商品的件重尺信息请继续使用半托管的接口更改，半托管商品通过POP接口更改了件重尺会直接报错。



# 三、API及改动点

**功能变更点：**

  1. **POP件重尺SKU粒度填写：** POP与半托件重尺整合，支持填写SKU维度尺寸、重量，原商品维度尺寸保留。



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片1_1765873817616__zrPs.png)

**流程图：**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片2_1765873830833__vXYo.png)

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
2| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
4| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
5| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
6| 新商品发布接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
7| 新商品编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
8| 半托管可升级SKU查询接口| aliexpress.pop.choice.draft.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.pop.choice.draft.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.pop.choice.draft.query&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
9| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
10| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
## 商品域涉及接口

### 商品发布相关接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
  
  


SKU维度新增如下字段：

**12/22变更宣导：**

**pop商品和半托管校验规则不同，请重点关注**

**校验逻辑：**

**1\. 新发品**

a. POP不做上下阈值校验 

b. 半托管：做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

**2.存量POP转半托：**

做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

  


**字段名**  
| **描述**  
| **示例**  
| **规则**| **备注**  
  
---|---|---|---|---  
**POP**| **半托管商品****存量POP转半托**  
package_height| 高| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_weight| 重| "1.221"| 必填最多3位小数| 必填最多3位小数大于0小于130|   
  
package_width| 宽| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_length| 长| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
original_box| 是否原箱| 1| 必填只能传1或者0| 必填只能传1或者0| 0：否，1 ：是  
special_product_type_list| 特殊商品类型| ["274526"，"274526"]| 选填可以多选只能传入枚举中的值| 选填可以多选只能传入枚举中的值| 274273:纯电274526:内电274452:弱磁274259:液体274511:粉末274363:膏体cj1043805:玩具枪1233870:宠物食品2025103:普货 (0205新增)﻿274442:强磁 (0205新增，仅支持pop)2025105:特敏 (0205新增，仅支持pop)2025104:外电 (0205新增，仅支持pop)  
  
  


  


**错误码：**

错误码| 错误含义  
---|---  
CHK_CHOICE_SKU_PACKAGE_ALLOW_EQUAL_LIMIT| 件重尺填写的数字没在范围内  
PRODUCT_PACKAGE_REQUIRED_VALIDATOR| 件重尺填写不合法  
SKU_ORIGINAL_BOX_REQUIRED_VALIDATOR| 是否原箱没填  
CHK_PRODUCT_TYPE_SPECIAL_TOOLS_ERROR| 玩具枪只支持玩具类目  
CHK_PRODUCT_NON_TOOLS_CAT_CONTAIN_SPEC_TAG_ERROR| 宠物食品只支持宠物类目  
CHK_AE_SPECIAL_PRODUCT_TYPE| 特货类型不在枚举内  
CHK_PRODUCT_TYPE_SPECIAL_ELECTRIC_ERROR| 选了纯电不支持选择强磁、液体  
CHK_AI_FREIGHT_TEMPLATE_SKU_INFO_READONLY| 使用了AI运费模板后不支持增删SKU或者更改件重尺  
CHK_POP_CHOICE_SKU_LOCK_FIELD_CAN_NOT_EDIT| 半托管商品通过POP接口更改件重尺  
  
  


### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.pop.choice.draft.query| 半托管查询可升级信息  
  
  


SKU维度新增如下字段：

12/22变更宣导：

pop商品和半托管校验规则不同，请重点关注

**校验逻辑：**

**1\. 新发品**

a. POP不做上下阈值校验 

b. 半托管：做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

**2.存量POP转半托：**

做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

  


**字段名**  
| **描述**  
| **示例**  
| **规则**| **备注**  
  
---|---|---|---|---  
**POP**| **半托管商品****存量POP转半托**  
package_height| 高| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_weight| 重| "1.221"| 必填最多3位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_width| 宽| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_length| 长| "1.22"| 必填最多3位小数| 必填最多3位小数大于0小于130|   
  
original_box| 是否原箱| 1| 必填只能传1或者0| 必填只能传1或者0| 0：否，1 ：是  
special_product_type_list| 特殊商品类型| ["274526"，"274526"]| 选填可以多选只能传入枚举中的值| 选填可以多选只能传入枚举中的值| 274273:纯电274526:内电274452:弱磁274259:液体274511:粉末274363:膏体cj1043805:玩具枪1233870:宠物食品274442:强磁 (0205新增，仅支持pop)2025105:特敏 (0205新增，仅支持pop)2025104:外电 (0205新增，仅支持pop)2025103:普货 (0205新增，仅支持pop)  
  
  


  


# 四、卖家工作台测试

测试类目：所有类目都支持

商品发布页面：

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片3_1765873844917__jfn2.png)

上下限校验：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图2_1766385617785__c4dy.png)

特货类型选中了纯电后禁编

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图3_1766385599699__nrOw.png)

---

## 中文原文

# 一、业务背景和价值

物流属性作为商品发布重要的商品信息，件重尺信息主要用于商品运费价格测算，以下3部分价值：

（1）平台需要对件重尺商品属性进行升级，从item维度填写细化到SKU纬度，从原来无序缺失变为有序完整；

（2）基于消费者的体验，升级运费线路的推荐，从原来一堆无序的线路选择走向成本最低，时效最快，体验最优的3-4条线路推荐，提升消费者感知；

（3）POP价格逐步从商家已确认价格的诊断走向商家发品价格推荐的前置优化。

# 二、时间节奏

2026/02/03变更宣导：

  1. **变更事项** ：商品接口特殊商品类型字段（special_product_type_list）新增枚举。
  2. **枚举类型** ：274442:强磁、2025105:特敏、2025104:外电 、2025103:普货 
  3. **发布时间** ：预计2026/02/05发布
  4. **变更范围** ：新增枚举仅支持POP商品，不支持半托管商品



1、项目范围：跨境POP、包含新发、存量编辑

2、卖家工作台上线时间：9/2上线灰测节奏

  1. 9/2：web端产品上线，内测商家灰度中
  2. 12/23：全覆盖（如有变更会提前同步ISV伙伴），**在此时间时间节点前ISV伙伴可以提供测试账号给到平台进行加白，便于功能测试。**



3、API上线时间（ISV可以正式调用的时间）：9/11上线

  1. 12/30：最晚于12/30开始对sku件重尺进行强校验，12/23-12/30期间所有商家可自由测试，无需单独加白。
  2. 2026/2/5:特殊商品类型新增枚举,本次新增枚举仅支持pop商品，不支持半托管商品。



4、其他注意事项：

  1. 整体流程没有发生任何变化，SKU维度新增了件重尺字段，老的商品维度物流尺寸、自定义计重也需要传。
  2. 半托管商品的件重尺信息请继续使用半托管的接口更改，半托管商品通过POP接口更改了件重尺会直接报错。



# 三、API及改动点

**功能变更点：**

  1. **POP件重尺SKU粒度填写：** POP与半托件重尺整合，支持填写SKU维度尺寸、重量，原商品维度尺寸保留。



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片1_1765873817616__zrPs.png)

**流程图：**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片2_1765873830833__vXYo.png)

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| pop商品查询| aliexpress.offer.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
2| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
3| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
4| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
5| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
6| 新商品发布接口| aliexpress.offer.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
7| 新商品编辑接口| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
8| 半托管可升级SKU查询接口| aliexpress.pop.choice.draft.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.pop.choice.draft.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.pop.choice.draft.query&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
9| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
10| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 历史api，SKU维度新增件重尺、是否原箱、特殊商品类型字段  
  
## 商品域涉及接口

### 商品发布相关接口

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
  
  


SKU维度新增如下字段：

**12/22变更宣导：**

**pop商品和半托管校验规则不同，请重点关注**

**校验逻辑：**

**1\. 新发品**

a. POP不做上下阈值校验 

b. 半托管：做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

**2.存量POP转半托：**

做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

  


**字段名**  
| **描述**  
| **示例**  
| **规则**| **备注**  
  
---|---|---|---|---  
**POP**| **半托管商品****存量POP转半托**  
package_height| 高| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_weight| 重| "1.221"| 必填最多3位小数| 必填最多3位小数大于0小于130|   
  
package_width| 宽| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_length| 长| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
original_box| 是否原箱| 1| 必填只能传1或者0| 必填只能传1或者0| 0：否，1 ：是  
special_product_type_list| 特殊商品类型| ["274526"，"274526"]| 选填可以多选只能传入枚举中的值| 选填可以多选只能传入枚举中的值| 274273:纯电274526:内电274452:弱磁274259:液体274511:粉末274363:膏体cj1043805:玩具枪1233870:宠物食品2025103:普货 (0205新增，支持pop、半托管)274442:强磁 (0205新增，仅支持pop)2025105:特敏 (0205新增，仅支持pop)2025104:外电 (0205新增，仅支持pop)  
  
  


  


**错误码：**

错误码| 错误含义  
---|---  
CHK_CHOICE_SKU_PACKAGE_ALLOW_EQUAL_LIMIT| 件重尺填写的数字没在范围内  
PRODUCT_PACKAGE_REQUIRED_VALIDATOR| 件重尺填写不合法  
SKU_ORIGINAL_BOX_REQUIRED_VALIDATOR| 是否原箱没填  
CHK_PRODUCT_TYPE_SPECIAL_TOOLS_ERROR| 玩具枪只支持玩具类目  
CHK_PRODUCT_NON_TOOLS_CAT_CONTAIN_SPEC_TAG_ERROR| 宠物食品只支持宠物类目  
CHK_AE_SPECIAL_PRODUCT_TYPE| 特货类型不在枚举内  
CHK_PRODUCT_TYPE_SPECIAL_ELECTRIC_ERROR| 选了纯电不支持选择强磁、液体  
CHK_AI_FREIGHT_TEMPLATE_SKU_INFO_READONLY| 使用了AI运费模板后不支持增删SKU或者更改件重尺  
CHK_POP_CHOICE_SKU_LOCK_FIELD_CAN_NOT_EDIT| 半托管商品通过POP接口更改件重尺  
  
  


### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.pop.choice.draft.query| 半托管查询可升级信息  
  
  


SKU维度新增如下字段：

12/22变更宣导：

pop商品和半托管校验规则不同，请重点关注

**校验逻辑：**

**1\. 新发品**

a. POP不做上下阈值校验 

b. 半托管：做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

**2.存量POP转半托：**

做上下阈值限制，长、宽、高 大于0小于350，且相加之和需要小于720；重量大于0小于130

  


**字段名**  
| **描述**  
| **示例**  
| **规则**| **备注**  
  
---|---|---|---|---  
**POP**| **半托管商品****存量POP转半托**  
package_height| 高| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_weight| 重| "1.221"| 必填最多3位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_width| 宽| "1.22"| 必填最多2位小数| 必填最多2位小数大于0小于350长宽高加和需要小于720|   
  
package_length| 长| "1.22"| 必填最多3位小数| 必填最多3位小数大于0小于130|   
  
original_box| 是否原箱| 1| 必填只能传1或者0| 必填只能传1或者0| 0：否，1 ：是  
special_product_type_list| 特殊商品类型| ["274526"，"274526"]| 选填可以多选只能传入枚举中的值| 选填可以多选只能传入枚举中的值| 274273:纯电274526:内电274452:弱磁274259:液体274511:粉末274363:膏体cj1043805:玩具枪1233870:宠物食品2025103:普货 (0205新增，支持pop、半托管)﻿274442:强磁 (0205新增，仅支持pop)2025105:特敏 (0205新增，仅支持pop)2025104:外电 (0205新增，仅支持pop)  
  
  


  


# 四、卖家工作台测试

测试类目：所有类目都支持

商品发布页面：

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图片3_1765873844917__jfn2.png)

上下限校验：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图2_1766385617785__c4dy.png)

特货类型选中了纯电后禁编

# ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_图3_1766385599699__nrOw.png)
