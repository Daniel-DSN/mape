# POP-POD定制-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1777
- **Section**: All Announcements
- **docId**: 1777
- **Author**: WB01077531
- **Last modified**: 2025-03-07 15:44:55
- **Views**: 6717

---

POP-POD定制-ISV对接手册

---

## 中文原文

# 一、业务背景和价值

基于强烈的市场诉求和客观的利润，当前AE卖家工作台已上线部分定制能力，现需要ISV伙伴们积极跟上平台节奏开发相关功能，以便为商家带来更多生意增量。

![](https://cdn.nlark.com/yuque/0/2025/png/2783828/1737339550028-5e4c72ce-2889-4d1d-8974-20f9cc077d39.png)

# 二、时间节奏

1、项目范围：**POP跨境**

2、卖家工作台上线时间：2025/01/17

3、灰测起止时间：卖家工作台已全量开放

4、API上线时间（ISV可以正式调用的时间）：新增**商品域** 6个API接口-**2月13日上线** ；**订单域** 无新增接口，2个接口优化升级，订单详情查询已上线，订单列表查询3月6日上线；

# 三、API及改动点

[AE定制产品功能2.0升级版操作指南【商家】](https://www.yuque.com/tianqing-dl2ii/xl009x/mm88gemrnnzxgp9h?singleDoc#)

## API权限组 

**定制商品相关API对应的权限组，需要是POP的ISV卖家才能够调用API接口。**

请先登录新开放平台：<https://open.aliexpress.com>

AE-商品

AE-交易

## 账号与授权关系 

### 账号授权关系 

为保障定制商品服务下商家能够快速使用isv服务进行相关操作，平台于北京时间xx年xx月xx号开始会陆续发布相关API，有需求的ISV伙伴可以快速对接起来，避免商家使用受到影响。

若ISV服务仍在有效期内，AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺可使用同一个授权token，数据授权依据账号升级协议中数据授权条款。

AE商家升级或者新注册账号后，新购买ISV服务，可应用于AE、CSP、Miravia、全托管、海外托管跨境、海外托管本地店铺多个店铺，数据授权仍按原AE服务市场授权链路

## 定制商品列表 

### POP定制商品API接口

这套API接口适用于**pop卖家发布定制商品** ，接口内部会根据商家身份并做相应平台及业务规则路由。详细参数信息点击各个API链接查看。

功能| API Path| API类目| 是否新增接口| 备注  
---|---|---|---|---  
1、查询定制商品可定制商品/已定制商品列表| aliexpress.customize.product.query| AE-商品| 新增，2.13号发布|   
  
2、查询单个商品定制信息| aliexpress.customize.product.detail| AE-商品| 新增，2.13号发布|   
  
3、提交商品定制信息| aliexpress.customize.product.submit| AE-商品| 新增，2.13号发布|   
  
4、查询定制字体样式/颜色| aliexpress.product.customize.font.query| AE-商品| 新增，2.13号发布|   
  
5、合图| aliexpress.product.customize.image.generate| AE-商品| 新增，2.13号发布|   
  
6、查询用户定制数据| aliexpress.product.customize.data.query| AE-商品| 新增，2.13号发布|   
  
7、新版交易订单详情查询| aliexpress.trade.new.redefining.findorderbyid | AE-交易| 优化升级，已发布|   
  
8、订单列表查询| aliexpress.trade.seller.orderlist.get| AE-交易| 优化升级，3.6号发布|   
  
  
## 商品接口详细清单 

### 1、查询定制商品可定制商品/已定制商品列表

#### 接口说明

  1. 查询定制商品可定制商品/已定制商品列表



#### 接口出入参

api：aliexpress.product.customize.query

  1. 核心入参说明



API参数名称| 参数类型| 必须| 描述| 示例  
---|---|---|---|---  
product_id| Number| false| 商品ID| 1005007245224871  
tab| String| true| 可加入：UNJOIN-；已加入：JOINED| UNJOIN  
page_no| Number| false| 第几页| 1  
page_size| Number| false| 分页大小，最大20| 10  
product_name| String| false| 商品标题| testItemName  
category_id| Number| false| 类目ID| 201248108  
  
  1. 核心响应字段



名称 | 类型 | 描述| 示例  
---|---|---|---  
success| String| 接口调用结果true or false| true  
model| Object| 返回的数据| {"data_list":[{"cro_reject_reason":"The content contains platform control information, such as politically sensitive terms.","product_id":1005007029954006,"audit_status":"reject"}],"page_info":{"current":1,"total":1,"page_size":20}}  
  
  1. data_list



Object[]| 返回的列表数据| [{"cro_reject_reason":"The content contains platform control information, such as politically sensitive terms.","product_id":1005007029954006,"audit_status":"reject"}]  
---|---|---  
  
  1. product_id



Number| 商品ID| 1005007029954006  
---|---|---  
  
  1. audit_status



String| 商品状态包括：审核驳回reject、审核通过pass，审核中approving| reject  
---|---|---  
  
  1. cro_reject_reason



String| 审核驳回原因| testReason  
---|---|---  
  
  1. cus_product_form



String| 定制类型| 标准定制：with_pic_cus_product非标准定制：no_pic_cus_product  
---|---|---  
  
  1. page_info



Object| 分页信息| {"current":1,"total":1,"page_size":20}  
---|---|---  
  
  1. current



Number| 当前页| 1  
---|---|---  
  
  1. total



Number| 总数量| 11  
---|---|---  
  
  1. page_size



Number| 分页大小| 10  
---|---|---  
msg_info| String| 错误信息| msg_info  
msg_code| String| 错误码| msg_code  
  
### 2、查询单个商品定制信息

#### 接口说明

  1. 查询单个商品定制信息



#### 接口出入参

api：aliexpress.product.customize.detail

  1. 核心入参说明



API参数名称  
| 参数类型| 必须| 描述| 示例  
---|---|---|---|---  
product_id| Number| true| 商品ID| 1005007245224871  
  
  1. 核心响应字段



名称 | 类型 | 描述| 示例  
---|---|---|---  
success| Object| 接口调用结果true or false| true  
  
  1. model



Object| 返回的数据| {"data_list":[{"cro_reject_reason":"The content contains platform control information, such as politically sensitive terms.","product_id":1005007029954006,"audit_status":"reject"}],"page_info":{"current":1,"total":1,"page_size":20}}  
---|---|---  
  
  1. cus_product_form



Boolean| 标准/非标准定制| 标准定制：with_pic_cus_product非标准定制：no_pic_cus_product  
  
---|---|---  
  
  1. period



Number| 定制周期| 11  
---|---|---  
  
  1. sku_list



Object[]| sku列表| [{"background_image":"https://ae01.alicdn.com/kf/S94ce639fb8614ddc9b3e59a9c22d4ae9k.jpg","cus_parts":[{"zone":{"container_height":600,"top":10,"left":10,"width":162,"container_width":600,"height":162},"title":"12","type":"text","text_max_count":22,"order":1}]},{"background_image":"https://ae01.alicdn.com/kf/S94ce639fb8614ddc9b3e59a9c22d4ae9k.jpg","cus_parts":[{"zone":{"container_height":600,"top":10,"left":10,"width":162,"container_width":600,"height":162},"title":"12","type":"text","text_max_count":22,"order":1}]}]  
---|---|---  
  
  1. cus_parts



Object[]| 定制信息| [{"zone":{"container_height":600,"top":10,"left":10,"width":162,"container_width":600,"height":162},"title":"12","type":"text","text_max_count":22,"order":1}]  
---|---|---  
  
  1. text_max_count



Number| 定制字数限制（最大200）| 22  
---|---|---  
  
  1. zone



Object| 定制区域信息| {"container_height":600,"top":10,"left":10,"width":162,"container_width":600,"height":162}  
---|---|---  
  
  1. top



Number| 原点（左上点）距上边的距离| 10  
---|---|---  
  
  1. left



Number| 原点（左上点）距左边的距离| 10  
---|---|---  
  
  1. width



Number| 区域宽| 162  
---|---|---  
  
  1. height



Number| 区域高| 162  
---|---|---  
  
  1. title



String| 定制项标题（最大25字符）| testTitle  
---|---|---  
  
  1. type



String| 定制项类型：文字类型text、图类型image、规格类型specs、材质类型material| text  
---|---|---  
  
  1. order



Number| 定制项顺序（1到6）| 1  
---|---|---  
  
  1. font_dTO_list



Object[]| 字体样式列表| [ { "value": "Georgia" }, { "value": "Arial" }]  
---|---|---  
  
  1. color_list



Object[]| 字体颜色列表| [ { "value": "#FFD700", "rgb": "255,215,0" }, { "value": "#C0C0C0", "rgb": "192,192,192" }]  
---|---|---  
  
  1. specs_list



Object[]| 规格列表| ["specs1", "specs2"]  
---|---|---  
  
  1. material_list



Object[]| 材质列表| ["material1", "material2"]  
---|---|---  
  
  1. background_image



String| 背景图（图片需来自图片银行| <https://ae01.alicdn.com/kf/S94ce639fb8614ddc9b3e59a9c22d4ae9k.jpg>  
---|---|---  
  
  1. mask_image



String| 蒙版图（图片需来自图片银行| <https://ae01.alicdn.com/kf/S94ce639fb8614ddc9b3e59a9c22d4ae9k.jpg>  
---|---|---  
  
  1. generate_image



String| 合成图（图片需来自图片银行| <https://ae01.alicdn.com/kf/S94ce639fb8614ddc9b3e59a9c22d4ae9k.jpg>  
---|---|---  
  
  1. sku_id



String| skuId| 123  
---|---|---  
  
  1. product_id



Number| 商品ID| 1005007353387194  
---|---|---  
  
  1. audit_status



String| 商品状态包括：审核驳回reject、审核通过pass，审核中approving| pass  
---|---|---  
  
  1. cro_reject_reason



String| 审核拒绝原因| testReason  
---|---|---  
msg_info| String| 错误信息| msg_info  
msg_code| String| 错误码| msg_code  
  
### 3、提交商品定制信息

#### 接口说明

  1. 提交商品定制信息



#### 接口出入参

api：aliexpress.local.service.product.edit

  1. 核心入参说明



API参数名称| 参数类型| 必须| 描述| 示例  
  
---|---|---|---|---  
  
  1. customizeDTO



Object| Object| 定制信息|   
  
---|---|---|---  
  
  1. cus_product_form



Boolean| true| 定制类型（标准定制：with_pic_cus_product、非标准定制：no_pic_cus_product）非标准定制只填写定制周期即可| with_pic_cus_product  
---|---|---|---  
  
  1. period



Number| true| 定制周期| 4  
---|---|---|---  
  
  1. sku_list



  
| Object[]| true| sku列表|   
  
---|---|---|---|---  
  
  1. cus_parts



Object[]| true| 定制项|   
  
---|---|---|---  
  
  1. text_max_count



Number| false| 定制字数限制（最大200）文字类型不能为空其他类型必须为空| 10  
---|---|---|---  
  
  1. zone



Object| true| 定制区域|   
  
---|---|---|---  
  
  1. top



Number| false| 原点（左上点）距上边的距离，定制项为文字或图片时必填| 129  
---|---|---|---  
  
  1. left



Number| false| 原点（左上点）距左边的距离，定制项为文字或图片时必填| 193  
---|---|---|---  
  
  1. width



Number| false| x| 235  
---|---|---|---  
  
  1. height



Number| false| 区域高，定制项为文字或图片时必填| 235  
---|---|---|---  
  
  1. title



String| true| 定制项标题（最大25字符）| testTitle  
---|---|---|---  
  
  1. type



String| true| 定制项类型：文字类型text、图类类型image、规格类型specs、材质类型material| text  
---|---|---|---  
  
  1. order



Number| true| 定制项顺序（1到6）| 1  
---|---|---|---  
  
  1. font_dTO_list



Object[]| false| 字体样式列表文字类型非必填其他类型必须为空| [ { "value": "Georgia" }, { "value": "Arial" }]  
---|---|---|---  
  
  1. color_list



Object[]| false| 字体颜色列表文字类型非必填其他类型必须为空| [ { "value": "#FFD700", "rgb": "255,215,0" }, { "value": "#C0C0C0", "rgb": "192,192,192" }]  
---|---|---|---  
  
  1. specs_list



Object[]| false| 规格列表type为规格型时可输入| ["specs1", "specs2"]  
---|---|---|---  
  
  1. material_list



Object[]| false| 材质列表type为材质型时可输入| ["material1", "material2"]  
---|---|---|---  
  
  1. background_image



String| true| 背景图（图片需来自图片银行）| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---|---  
  
  1. mask_image



String| false| 蒙版图（图片需来自图片银行）| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---|---  
  
  1. generate_image



String| false| 合成图（图片需来自图片银行）蒙版图和合成图要么同时存在，要么同时不存在，且合图url必须由合图接口通过背景图&蒙版图生成| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---|---  
  
  1. sku_id



String| true| sku_id| 12000039932902207  
---|---|---|---  
  
  1. product_id



Number| true| 商品ID| 1005007245224871  
---|---|---|---  
  
  1. 核心响应字段



名称 | 类型| 描述  
---|---|---  
product_id| Number| 商品idProduct ID  
success| Boolean| 返回结果，成功，失败Return result, success, failure  
  
### 4、查询定制字体样式/颜色

#### 接口说明

  1. 查询定制字体样式/颜色



#### 接口出入参

api：aliexpress.product.customize.font.query

  1. 核心入参说明



API参数名称| 参数类型| 必须| 描述| 示例  
---|---|---|---|---  
queryType| String| true| 字体style/颜色color| style  
language| String| true| 语言| en_US  
  
  1. 核心响应字段



名称| 类型| 描述  
---|---|---  
success| Boolean| 返回结果，成功，失败Return result, success, failure  
  
  1. data_list



java.util.List<com.taobao.gpf.client.customize.response.CustomizeCommonDTO>|   
  
---|---  
  
  1. label



String| 颜色  
---|---  
  
  1. value



String| 颜色16进制值  
---|---  
  
  1. rgb



String| 颜色rgb  
---|---  
  
### 5、定制商品-合图

#### 接口说明

  1. 合图



#### 接口出入参

api：aliexpress.product.customize.image.generate

  1. 图片宽高可该api获取：aliexpress.photobank.redefining.uploadimage（宽高不能低于800，且二者宽高必须一致）
  2. 核心入参说明



API参数名称| 参数类型| 必须| 描述| 示例  
---|---|---|---|---  
background_image_url| String| true| 背景图url| <https://ae01.alicdn.com/kf/S6c4a833153d74c1f8a2d857f155e2d69S.jpeg>  
mask_image_url| String| true| 蒙版图| <https://ae01.alicdn.com/kf/Sd8cf22f523c04c0595fd4811b96ee243p.png>  
  
  1. 核心响应字段



名称 | 类型| 描述|   
  
---|---|---|---  
success| Boolean| 返回结果，成功，失败Return result, success, failure|   
  
model| String| 合图URLGenerate Image URL|   
  
msg_info| String| 错误信息| msg_info  
msg_code| String| 错误码|   
  
  
  


### 6、查询定制商品订单关联的用户定制数据

#### 接口说明

  1. 查询定制商品订单关联的用户定制数据



如何区分定制商品订单？

判断从订单详情接口查询结果中是否有 `customize_info_id`字段，如果存在且值不为空，则为定制商品订单，其值为定制信息ID，查询用户定制数据需传入该字段

#### 接口出入参

api：aliexpress.product.customize.data.query

  1. 核心入参说明



API参数名称| 参数类型| 必须| 描述| 示例  
---|---|---|---|---  
customize_info_id| Number| true| 定制信息ID| 120000222293914  
locale| String| false| 语言_ 国家| en_US  
  
  1. 核心响应字段



名称| 类型 | 描述| 示例  
---|---|---|---  
success| String| 接口调用结果true or false| true  
model| Object| 返回的定制数据  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"itemId": 111222233,

"skuId": 2323211112,

"customizeInfoId": 120534774293914,

"picUrl": "https://ae01.alicdn.com/kf/xxxx.png",

"picWidth": 600,

"picHeight": 600,

"maskPicUrl": "https://ae01.alicdn.com/kf/xxx.png",

"maskPicWidth": 600,

"maskPicHeight": 600,

"customizeOrderHasCanceled": false,

"customizeInfoHasRisk": false,

"customizePicUrl": "https://ae01.alicdn.com/kf/xxx.png",

"customizeStatus": "READONLY",

"customizeItems": [

{

"contentValue": "https://ae01.alicdn.com/kf/xxx.jpg",

"limitRectF": {

"containerHeight": null,

"top": 25,

"left": 0,

"width": 162,

"containerWidth": null,

"height": 162

},

"maxSize": 10240,

"attributes": {},

"lintText": "Please upload a JPEG or PNG file up to 10 MB.",

"title": "shimu_test1_tupian1",

"type": "image",

"contentSnipingUrl": "https://ae01.alicdn.com/kf/xxx.png",

"key": "image_2",

"content": {

"originUrl": "https://ae01.alicdn.com/kf/xxx.jpg",

"width": "321",

"height": "642"

},

"contentRectF": {

"top": 0,

"left": 40,

"width": 80,

"height": 161

}

},

{

"contentValue": "happy new year",

"limitRectF": {

"top": 405,

"left": 0,

"width": 162,

"height": 162

},

"maxSize": 20,

"attributes": {

"fontColorTitle": "Color",

"fontColorList": [

"#FFD700"

],

"fontFamilyList": [

{

"key": "Impact",

"url": "https://xxx.cdn.com/fonts/Aliexpress-PuHuiTi-Heavy.ttf"

}

],

"fontFamilyTitle": "Font"

},

"lintText": "Please enter your customized text here.",

"title": "shimu_test1_wenzi1",

"type": "text",

"contentSnipingUrl": null,

"key": "text_1",

"content": {

"fontFamily": "Impact",

"color": "#FFD700",

"text": "happy new year"

},

"contentRectF": {

"containerHeight": null,

"top": 64,

"left": 0,

"width": 161,

"containerWidth": null,

"height": 31

}

},

{

"contentValue": "option-5",

"limitRectF": null,

"maxSize": 0,

"attributes": {

"optionMap": {

"option-2": "Trench Coat",

"option-3": "Overcoat",

"option-0": "Single-breasted Coat",

"option-1": "Double-breasted Coat",

"option-4": "Raincoat",

"option-5": "Topcoat"

}

},

"lintText": null,

"title": "shimu_test1_guige1",

"type": "enum",

"contentSnipingUrl": null,

"key": "enum_3",

"content": {

"selected": "option-5"

},

"contentRectF": null

},

{

"contentValue": "option-2",

"limitRectF": null,

"maxSize": 0,

"attributes": {

"optionMap": {

"option-2": "Cotton",

"option-3": "Polyester",

"option-0": "Wool",

"option-1": "Cashmere",

"option-6": "Leather",

"option-4": "Nylon",

"option-5": "Suede"

}

},

"lintText": null,

"title": "shimu_test1_caizhi1",

"type": "enum",

"contentSnipingUrl": null,

"key": "enum_4",

"content": {

"selected": "option-2"

},

"contentRectF": null

}

]

},

  
  
---  
  
  1. product_id



  
| Number| 商品ID| 1005007029954006  
---|---|---|---  
  
  1. sku_id



Number| SKU ID| 12000039932902207  
---|---|---  
  
  1. customize_info_id



Number| 定制信息ID| 12235344293914  
---|---|---  
  
  1. pic_url



String| 背景图URL| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---  
  
  1. pic_width



Number| 背景图宽度| 600  
---|---|---  
  
  1. pic_height



Numer| 背景图高度| 800  
---|---|---  
  
  1. mask_pic_url



String| 蒙版图URL| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---  
  
  1. mask_pic_width



Number| 蒙版图宽度| 600  
---|---|---  
  
  1. mask_pic_height



Number| 蒙版图高度| 800  
---|---|---  
  
  1. customize_info_has_risk



Boolean| 定制信息是否有风险| false  
---|---|---  
  
  1. customize_pic_url



String| 定制效果图| <https://ae01.alicdn.com/kf/xxx.jpg>  
---|---|---  
  
  1. customize_items



Object[]| 定制项信息| {"current":1,"total":1,"page_size":20}  
---|---|---  
  
  1. title



String| 定制项标题| Customize Text  
---|---|---  
  
  1. type



String| 定制项类型text、image、enum（材质、规格均为枚举类型）| Text  
---|---|---  
  
  1. limit_react_f



Object| 可定制区域仅图文类型的定制项有值| {"top":405,"left":0,"width":162,"height":162}  
---|---|---  
  
  1. top



Number| 原点（左上点）距上边的距离|   
  
---|---|---  
  
  1. left



Number| 原点（左上点）距左边的距离|   
  
---|---|---  
  
  1. width



Number| 定制区域宽|   
  
---|---|---  
  
  1. height



Number| 定制区域高|   
  
---|---|---  
  
  1. content_react_f



Object| 用户在可定制区域内调整结果仅图文类型的定制项有值| {"top":0,"left":40,"width":80,"height":161}  
---|---|---  
  
  1. top



Number|   
|   
  
---|---|---  
  
  1. left



Number|   
|   
  
---|---|---  
  
  1. width



Number|   
|   
  
---|---|---  
  
  1. height



Number|   
|   
  
---|---|---  
  
  1. content_sniping_url



String| 定制区域效果图url，即contentRectF和limitRectF的交集区域图像仅图文类型的定制项有值| https://xxx.cdn.com/kf/xxx.jpg  
---|---|---  
  
  1. content



String| 定制项数据，JSON字符串，定制项类型相关文本类型（type=text）：  
---|---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"fontFamily": "Impact",

"color": "#FFD700",

"text": "happy new year"

}

  
图片类型（type=image）：  
---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"originUrl": "https://ae01.alicdn.com/kf/xxxx.jpg",

"width": "321",

"height": "642"

}

  
枚举类型（type=enum）：  
---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"selected": "option-5"

}

  
|   
  
---|---  
  
  1. attributes



String| 定制项扩展属性 JSON字符串，定制项类型相关文本类型（type=text）：  
---|---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"fontColorList": [

"#FFD700"

],

"fontFamilyList": [

{

"key": "Impact",

"url": "https://xxx.cdn.com/xxx/Aliexpress-PuHuiTi-Heavy.ttf"

}

]

}

  
图片类型（type=image）：  
---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{}

  
枚举类型（type=enum）：  
---  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"optionMap": {

"option-2": "Trench Coat",

"option-3": "Overcoat",

"option-0": "Single-breasted Coat",

"option-1": "Double-breasted Coat",

"option-4": "Raincoat",

"option-5": "Topcoat"

}

}

  
|   
  
---|---  
  
|   
|   
|   
  
msg_info| String| 错误信息| msg_info  
msg_code| String| 错误码| msg_code  
  
  


### 7、订单详情查询

#### 接口说明

定制商品详细信息支持isv查询，订单支持返回定制信息id

实现方式：ERP通过交易订单输入订单号查询定制信息id，通过定制信息id查询定制域接口获取具体定制文字或图片的详细信息

#### 接口出入参

API：aliexpress.trade.new.redefining.findorderbyid

API出入参见官网，[API Reference - AliExpress Open Platform](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2e294bd6mO8znZ&_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)

新增返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

![](https://cdn.nlark.com/yuque/0/2025/png/712082/1738984932707-e71c2701-8488-40c5-a42c-42ee050d02d2.png)

  


举例定制品订单：8192749420052002

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

extend_map : {\"siteLanguage\":\"en_US\",\"hscode\":\"9403609000\",\"endReason\":\"buyer_pay_timeout\",\"customizeInfoId\":\"400000068008002\",\"wc\":\"ae_marketplace\"}

  


### 8、订单列表查询

#### 接口说明

查询订单列表，出参里新增定制信息ID，支持通过该接口批量查询到订单以及该批订单下的定制信息ID

实现方式：ERP通过订单列表里的定制信息id，查询定制域接口获取具体定制文字或图片的详细信息

#### 接口出入参

API：aliexpress.trade.seller.orderlist.get

API出入参见官网，[API Reference - AliExpress Open Platform](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.bfd33b532KXJ8T#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)

新增返回定制信息id：**customizeInfoId，** 是子订单的扩展信息

![](https://cdn.nlark.com/yuque/0/2025/png/46412167/1741246182654-2439c016-bd2c-45fb-8a9f-a7970e229e27.png)

###
