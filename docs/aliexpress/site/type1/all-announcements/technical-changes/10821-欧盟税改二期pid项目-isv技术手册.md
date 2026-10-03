# 欧盟税改二期PID项目-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=10821
- **Section**: All Announcements / Technical Changes
- **docId**: 10821
- **Author**: WB607948
- **Last modified**: 2026-09-30 17:39:53
- **Views**: 1166

---

# 1、业务背景和价值

PID 指的是跨境电商B2C进口产品标识符（Product Identifier）。这是欧盟海关为了加强产品安全监管、将低价值小包重新纳入监管体系而推出的一项全新申报要求。

所有入境欧盟的B2C电商包裹，海关申报时需提供PID；如信息不填写，或填写不准确，可能导致商品审核异常、销售受限，或影响清关流程。法规生效时间：11月1日

其中涉及需要商家填写的PID有：SKU编码（通用），ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），ENA/UPC/GTIN编码（通用，三者有一即可）。

本次需要限制SKU编码为**必填** ，**新增必填：** ISBN编码（仅书籍类目），**新增选填：** UDI-DI（仅医疗类目），UPC/GTIN编码。

# 2、时间节奏

2.1、项目范围：全托管、半托管、POP

2.2、AE卖家工作台上线时间：929 sku编码必填，1015新增ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），UPC/GTIN编码。

2.3、API上线时间（ISV可以正式调用的时间）：sku编码必填--0929，新增ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），UPC/GTIN编码，全托管新增ean_code编码--1015。

2.4、ISV不改造对商家的具体影响：无法发品，欧盟不可售卖，欧盟订单关单。

2.5、其他注意事项，如有请补充：

  * **10月20日** 发品未提交SKU编码，将触发发品拦截。
  * 10月30日发品未提交ISBN编码，将触发发品拦截。



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

编码简介，仅供参考，不构成任何法律意见或建议。

PID类型| 编码口径| 字段【值】  
---|---|---  
**商家PID** （M-PID）由平台/商家指定| SKU ID| 平台自动生成  
**非标准化制造商PID** （NS-PID）由制造商指定|  _SKU编码_|  商家填写  
**标准化制造商PID** （S-PID）由制造商指定| 分类目：ISBN（必填）、UDI-DI（选填）全量（三选一）：GTIN、EAN、UPC| 商家填写  
编码| 编码定义| 编码类型| 适用品类  
---|---|---|---  
**GTIN** 家族，包含：

  * **GTIN‑13（旧称 EAN‑13）：** 全球零售单品主流（含中国、欧洲、日韩、澳新等）
  * **GTIN‑12（旧称 UPC‑A）：** 北美（美/加）零售历史主流
  * **GTIN‑8（旧称 EAN‑8）：** 包装面积太小的商品：口香糖、单支唇膏、小样、香烟盒内包等（资源稀缺，需单独申请）
  * **GTIN‑14：** 非零售的箱、托、中包

| GTIN = Global Trade Item Number，全球贸易项目代码。凡是"会被订货、开票、结算、扫码的东西"，都用 GTIN| 国际通用（GS1 体系）| 通用类目  
  
  * ISBN（图书、单册出版物）

| 

  * ISBN：出版物专有

| 专属类目| 图书  
  
  * UDI‑DI（医疗器械）

| 

  * UDI：医疗器械唯一标识

| 专属类目| 医疗器械  
  
卖家工作台会在SKU表格增加对应字段

## 3.2API介绍

### **3.2.1API列表**

|  序号| API名称| path| url| 改动点  
---|---|---|---|---|---  
| 1| 类目查询| aliexpress.category.tree.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| 出参的feature中新增字段PID_ISBN_UDIDI，分为三种情况处理

  1. 标不存在，证明当前类目支持GTIN和UPC选填
  2. 标的值为ISBN，证明当前类目要求ISBN，必填
  3. 标的值为UDIDI证明当前类目UDIDI非必填

  
| 2| 类目查询| aliexpress.category.redefining.getpostcategorybyid| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193495.0.0.789f6ec6xCEsHT#/api?cid=20897&path=aliexpress.category.redefining.getpostcategorybyid&methodType=GET/POST)| 同上  
| 3| pop商品查询| aliexpress.offer.product.query| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 历史api，SKU维度新增4个字段，按需传递：

  1. isbn
  2. udi
  3. gtin
  4. upc

另外sku_code改为必填  
| 4| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)  
| 5| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)  
| 6| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)  
| 7| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)  
| 8| 新商品发布接口| aliexpress.offer.product.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)  
| 9| 新商品编辑接口| aliexpress.offer.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)  
| 10| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)  
| 11| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)  
| 12| 全托管商品发布| aliexpress.choice.product.post| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)  
| 13| 全托管商品编辑| aliexpress.choice.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)  
| 14| 全托管店铺-查询单个商品详情| aliexpress.choice.product.query| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)  
  
### **3.2.2API改造详情**

#### **商品发布相关接口**

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
aliexpress.choice.product.post  
aliexpress.choice.product.edit  
  
  1. SKU维度新增如下字段：

字段名| 描述| 示例| 规则| 备注  
---|---|---|---|---  
isvn| ISBN码| 123213| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
udi| UDI码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
gtin| gtin码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
upc| upc码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
  
  2. sku编码字段改为必填



**在10月20前未传该字段，新发商品和编辑商品都会拦截报错**

**存量商品也需要ISV进行修改，其中部分商品会下发到修改任务中提示修改**

**错误码：**

错误码| 错误含义  
---|---  
CHK_SKU_CODE_NULL| SKU编码为空  
CODE_VALIDATE_ERROR| 输入的码不符合规范  
  
### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.choice.product.query| 查询全托管信息  
  
返回的结果SKU维度新增如下字段：

字段名| 描述| 示例| 规则| 备注  
---|---|---|---|---  
isvn| ISBN码| 123213| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
udi| UDI码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
gtin| gtin码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
upc| upc码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|

---

## 中文原文

# 1、业务背景和价值

PID 指的是跨境电商B2C进口产品标识符（Product Identifier）。这是欧盟海关为了加强产品安全监管、将低价值小包重新纳入监管体系而推出的一项全新申报要求。

所有入境欧盟的B2C电商包裹，海关申报时需提供PID；如信息不填写，或填写不准确，可能导致商品审核异常、销售受限，或影响清关流程。法规生效时间：11月1日

其中涉及需要商家填写的PID有：SKU编码（通用），ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），ENA/UPC/GTIN编码（通用，三者有一即可）。

本次需要限制SKU编码为**必填** ，**新增必填：** ISBN编码（仅书籍类目），**新增选填：** UDI-DI（仅医疗类目），UPC/GTIN编码。

# 2、时间节奏

2.1、项目范围：全托管、半托管、POP

2.2、AE卖家工作台上线时间：929 sku编码必填，1015新增ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），UPC/GTIN编码。

2.3、API上线时间（ISV可以正式调用的时间）：sku编码必填--0929，新增ISBN编码（仅书籍类目），UDI-DI（仅医疗类目），UPC/GTIN编码--1015。

2.4、ISV不改造对商家的具体影响：无法发品，欧盟不可售卖，欧盟订单关单。

2.5、其他注意事项，如有请补充：

  * **10月20日** 发品未提交SKU编码，将触发发品拦截。
  * 10月30日发品未提交ISBN编码，将触发发品拦截。



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

编码简介，仅供参考，不构成任何法律意见或建议。

PID类型| 编码口径| 字段【值】  
---|---|---  
**商家PID** （M-PID）由平台/商家指定| SKU ID| 平台自动生成  
**非标准化制造商PID** （NS-PID）由制造商指定|  _SKU编码_|  商家填写  
**标准化制造商PID** （S-PID）由制造商指定| 分类目：ISBN（必填）、UDI-DI（选填）全量（三选一）：GTIN、EAN、UPC| 商家填写  
编码| 编码定义| 编码类型| 适用品类  
---|---|---|---  
**GTIN** 家族，包含：

  * **GTIN‑13（旧称 EAN‑13）：** 全球零售单品主流（含中国、欧洲、日韩、澳新等）
  * **GTIN‑12（旧称 UPC‑A）：** 北美（美/加）零售历史主流
  * **GTIN‑8（旧称 EAN‑8）：** 包装面积太小的商品：口香糖、单支唇膏、小样、香烟盒内包等（资源稀缺，需单独申请）
  * **GTIN‑14：** 非零售的箱、托、中包

| GTIN = Global Trade Item Number，全球贸易项目代码。凡是"会被订货、开票、结算、扫码的东西"，都用 GTIN| 国际通用（GS1 体系）| 通用类目  
  
  * ISBN（图书、单册出版物）

| 

  * ISBN：出版物专有

| 专属类目| 图书  
  
  * UDI‑DI（医疗器械）

| 

  * UDI：医疗器械唯一标识

| 专属类目| 医疗器械  
  
  


## 3.2API介绍

### **3.2.1API列表**

|  序号| API名称| path| url| 改动点  
---|---|---|---|---|---  
| 1| 类目查询| aliexpress.category.tree.list| [文档](https://open.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| 出参的feature中新增字段PID_ISBN_UDIDI，分为三种情况处理

  1. 标不存在，证明当前类目支持GTIN和UPC选填
  2. 标的值为ISBN，证明当前类目要求ISBN，必填
  3. 标的值为UDIDI证明当前类目UDIDI非必填

  
| 2| 类目查询| aliexpress.category.redefining.getpostcategorybyid| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193495.0.0.789f6ec6xCEsHT#/api?cid=20897&path=aliexpress.category.redefining.getpostcategorybyid&methodType=GET/POST)| 同上  
| 3| pop商品查询| aliexpress.offer.product.query| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.query&methodType=GET/POST)| 1、SKU维度新增4个字段，按需传递：isbn、udi、gtin、upc2、sku_code改为必填3、全托管相关接口新增ean_code  
| 4| 查询草稿箱里的产品信息| aliexpress.offer.draftproduct.get| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.draftproduct.get&methodType=GET/POST)  
| 5| 获取单个产品信息| aliexpress.postproduct.redefining.findaeproductbyid| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.findaeproductbyid&methodType=GET/POST)  
| 6| 老商品编辑接口| aliexpress.postproduct.redefining.editaeproduct| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.editaeproduct&methodType=GET/POST)  
| 7| 老商品发布接口| aliexpress.postproduct.redefining.postaeproduct| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.postproduct.redefining.postaeproduct&methodType=GET/POST)  
| 8| 新商品发布接口| aliexpress.offer.product.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.post&methodType=GET/POST)  
| 9| 新商品编辑接口| aliexpress.offer.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)  
| 10| 半托管商品新发一阶段pop信息草稿保存接口| aliexpress.offer.pop.choice.draft.post| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.offer.pop.choice.draft.post&methodType=GET/POST)  
| 11| 半托管商品草稿编辑接口| aliexpress.draft.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)  
| 12| 全托管商品发布| aliexpress.choice.product.post| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)  
| 13| 全托管商品编辑| aliexpress.choice.product.edit| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)  
| 14| 全托管店铺-查询单个商品详情| aliexpress.choice.product.query| [接口文档](https://open.aliexpress.com/doc/api.htm#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)  
  
### **3.2.2API改造详情**

#### **商品发布相关接口**

aliexpress.postproduct.redefining.editaeproduct  
---  
aliexpress.postproduct.redefining.postaeproduct  
aliexpress.offer.product.post  
aliexpress.offer.product.edit  
aliexpress.offer.pop.choice.draft.post  
aliexpress.draft.product.edit  
aliexpress.choice.product.post  
aliexpress.choice.product.edit  
  
  1. SKU维度新增如下字段：

字段名| 描述| 示例| 规则| 备注  
---|---|---|---|---  
isvn| ISBN码| 123213| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
udi| UDI码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
gtin| gtin码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
upc| upc码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
ean_code  
| EanCode码| 21321| 13位或者8位纯数字pop和半托接口已存在、全托管接口中新增ean_code|   
  
  2. sku编码字段改为必填



**在10月20前未传该字段，新发商品和编辑商品都会拦截报错**

**存量商品也需要ISV进行修改，其中部分商品会下发到修改任务中提示修改**

**错误码：**

错误码| 错误含义  
---|---  
CHK_SKU_CODE_NULL| SKU编码为空  
CODE_VALIDATE_ERROR| 输入的码不符合规范  
  
### 商品查询相关接口

aliexpress.offer.draftproduct.get| 查询草稿箱里的产品信息  
---|---  
aliexpress.offer.product.query| 商品查询新接口  
aliexpress.postproduct.redefining.findaeproductbyid| 获取单个产品信息  
aliexpress.choice.product.query| 查询全托管信息  
  
返回的结果SKU维度新增如下字段：

字段名| 描述| 示例| 规则| 备注  
---|---|---|---|---  
isvn| ISBN码| 123213| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
udi| UDI码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
gtin| gtin码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
upc| upc码| 12321| 

  * 只允许字符串a-z、A-Z、0-9、-、\、/、_、:
  * 长度最长50

|   
ean_code  
| EanCode码| 21321| 13位或者8位纯数字pop和半托接口已存在、全托管接口中新增ean_code|
