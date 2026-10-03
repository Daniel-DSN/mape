# 欧盟合规-POP3PL 商家发货实物合规检-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=10071
- **Section**: All Announcements / Important Notice
- **docId**: 10071
- **Author**: WB607948
- **Last modified**: 2026-09-10 15:20:48
- **Views**: 2304

---

# 1、业务背景和价值

对商家的影响，例如提升效率/降低资损/提升订单转化等等

**背景：**

欧盟 GPSR（Regulation (EU) 2023/988，2024.12.13 生效）要求所有流入欧盟市场的消费品，在实物外包装上载明：制造商名称与联系方式、欧盟境内责任人（EU Responsible Person）信息、品名/型号/批次号、必要的安全警告语与图标；适用产品同时需附带 CE 标识。资料不足的商品可被成员国市场监管部门下架、罚款，并触发 DSA（Regulation (EU) 2022/2065）项下平台连带责任——依据 DSA Art.30，平台不得允许交易者信息不完整的产品上架。AE 已于 2024 年发布 GPSR 要求（rule.aliexpress.com/rule-channels/36963666/191617880），但在 POP 模式下缺少强管控与有效治理。基于当前 DSA 风险合规要求，需将**平台发货商品的标签合规率提升至 99%** 。POP商家使用3PL（线下发货）受实操层面影响无法做仓内实物检查，需要在声明发货前上传标签实拍图；通过平台审核后，可以继续完成后续发货操作。

**价值：**

  1. 平台对欧盟合规率达成
  2. 3PL-GMV合规前提下最大限度保留



# 2、时间节奏

2.1、项目范围：POP跨境（欧盟订单）- 不含半托管

2.2、AE卖家工作台上线时间：灰测时间：9.2开始，9.14全量

2.3、ISV灰测逻辑：

  * 加白测试，提供商家id联系平台技术支持加白
  * 加白后商家支持按比例命中抽查订单，由于无法确保一定命中，建议ISV参考文档中提供的参数模版自行模拟测试



2.4、API上线时间（ISV可以正式调用的时间）：9.9

2.5、**ISV期望上线时间：10.15**

2.5、ISV不改造对商家的具体影响：当前ISV与发货台声发隔离，即未完成改造前不影响声发；但10.8后会取消隔离，ISV链路的合规校验也会开始卡控，不改造或改造未完成将影响声明发货

# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

## 3.2 API介绍

### **3.2.1API列表清单**

**序号**|  分类| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---|---  
**1**|  交易| 新版交易订单详情查询| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 新增抽检标识子单的extend_map 新增字段"croInsp" , 如果返回了这个key说明是抽检子订单  
**2**|  合规| 上传合规检查信息-自动审核| aliexpress.trade.compliance.order.aicheck| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.aicheck](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.aicheck)| 新增接口  
**3**|  上传合规检查信息-人工审核| aliexpress.trade.compliance.order.manualcheck| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.manualcheck](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.manualcheck)| 新增接口  
**4**|  批量查询交易单合规检查信息| aliexpress.trade.compliance.order.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.query](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.query)| 新增接口  
**5**|  物流| 发货订单应发信息查询| aliexpress.asf.seller.cb.fulfillment.info.get| [https://open.aliexpress.com/doc/api.htm?#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST)| 新增接口  
  
### **3.2.2API详情介绍**

#### **3.2.2.1新版交易订单详情查询**

**接口地址** ：aliexpress.trade.new.redefining.findorderbyid

  


**改动点：**

子单的extend_map 是一个json格式的字符串，解析出来后，如果包含 "croInsp" 这个key, 说明是抽检子订单

**示例：**

extend_map 字段样例

{\"rs\":\"{\\\\\"s_c_d\\\\\":{\\\\\"timeoutType\\\\\":96,\\\\\"newGood\\\\\":true,\\\\\"qualifiedTime\\\\\":1788870837710}}\",\"siteLanguage\":\"en_US\",\**"croInsp\":\"{\\\\\"dsaHit\\\\\":1,\\\\\"packImgReq\\\\\":1,\\\\\"itemImgReq\\\\\":1}\** ",\"hscode\":\"8504409590\",\"sendGoodsCountryCode\":\"CN\",\"length\":\"8\",\"width\":\"8\",\"already_taxed\":\"true\",\"weight\":\"8.000\",\"wc\":\"ae_marketplace\",\"seller_sku_package_info\":\"{\\\\\"length\\\\\":1.0,\\\\\"width\\\\\":1.0,\\\\\"weight\\\\\":1.0,\\\\\"height\\\\\":1.0}\",\"height\":\"8\"}

#### **3.2.2.2****发货订单应发信息查询**

入参交易单号：

  


入参示例：

出参示例：

#### **3.2.2.3****批量查询交易单合规检查信息**

可查询单个交易主单下，多个交易子单的合规检查结果

  


**入参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| ["1122488990056440", "1122488990066440"]| 交易子单 id 列表  
  
**出参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
msg| String| 必须| "SUCCESS"| 状态信息  
code| String| 必须| "200"| 状态码  
success| Boolean| 必须| true| 是否成功  
data| Object[]| 必须| | 合规检查信息  
data->can_appeal| Boolean| 必须| false| 是否可人工申诉  
data->child_trade_order_id| String| 必须| "1122488990056440"| 交易子单 id  
data->audit_history| Object[]| 必须| | 审核历史列表  
data->audit_history->audit_time| Long| 必须| 1787809020000| 审核完成时间，Unix 毫秒时间戳；审核中为空  
data->audit_history->audit_submit_time| Long| 必须| 1787801744000| 提交审核时间，Unix 毫秒时间戳  
data->audit_history->audit_status| String| 必须| "PASS"| 审核状态：AUDITING / PASS / REJECT  
data->audit_history->audit_type| String| 必须| "MANUAL_AUDIT"| 审核类型：AI_AUDIT / MANUAL_AUDIT  
data->audit_history->package_images| String[]| 必须| [""]| 上传的外包装图片列表  
data->audit_history->item_images| String[]| 必须| [""]| 上传的本体图片列表  
data->audit_history->rejectReason| String| 必须| 制造商地址缺失；欧盟负责人名称缺失等| 审核拒绝原因；非 REJECT 状态为空@郭宇翔(洛羽) 示例  
  
#### **3.2.2.4****上传合规检查信息-自动审核**

**接口地址：** aliexpress.trade.compliance.order.aicheck

在物流发货节点，如果订单要求进行合规信息检查，则使用该接口可进行自动审核（AI检）形式的检查信息上传。检查信息包括图片的本体图与外包装图。审核结果通过「发货订单应发信息查询接」口获取

上传前可使用 aliexpress.photobank.redefining.uploadimageforsdk 将图片转为 URL 传入。

**入参说明：**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
item_id| String| 必须| "1005002391434325"| 商品 id  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| "1122591710026440"| 交易子单 id  
item_image_urls| String[]| 必须| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D)"]| 商品本体图列表  
package_image_urls| String[]| 必须| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D)","[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D)"]| 商品外包装图列表  
  
#### **3.2.2.5****上传合规检查信息-人工审核**

在物流发货节点，如果交易子单至少有一次不通过的自动审核，则可以进行人工审核（是否可进行人工审核在审核信息接口有返回，人工审核只能进行一次）。人工审核超时会有兜底处理，时效性会基于上线后的运行情况来定。审核结果通过「发货订单应发信息查询接」口获取

上传前可使用 aliexpress.photobank.redefining.uploadimageforsdk 将图片转为 URL 传入。

  


**入参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
item_id| String| 必须| "1005002391434325"| 商品 id  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| "1122591710026440"| 交易子单 id  
item_image_urls| String[]| 可选| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D)"]| 商品本体图列表，传了则会直接使用，不传会默认使用最近一次审核不通过的审核记录的图片  
package_image_urls| String[]| 可选| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D)","[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D)"]| 商品外包装图列表，传了则会直接使用，不传会默认使用最近一次审核不通过的审核记录的图片  
appeal_text| String| 必须| "xxxx"| 人工审核可以输入文本内容，字符长度不超过1000  
  
### **3.2.3 接口错误码**

提交机审/人审的错误码：

**错误码**| **错误信息**| **描述**  
---|---|---  
400| 交易主单ID不能为空| 参数校验  
交易子单ID不能为空| 参数校验  
商品ID不能为空| 参数校验  
未获取到商家ID，请确认已正确授权| 参数校验，未正常授权  
缺少必需的外包装图片| 参数校验  
缺少必需的商品本体图片| 参数校验  
申诉文本最多1000字| 参数校验  
存在进行中的人工审核任务| 有人工审核任务在进行中，拒绝提交机审  
当前审核状态不允许申诉| 存在机审不通过的审核任务才可以进行人审  
500| 审核受理失败| 审核服务内部错误，预期之外的错误，反馈排查

---

## 中文原文

# 1、业务背景和价值

对商家的影响，例如提升效率/降低资损/提升订单转化等等

**背景：**

欧盟 GPSR（Regulation (EU) 2023/988，2024.12.13 生效）要求所有流入欧盟市场的消费品，在实物外包装上载明：制造商名称与联系方式、欧盟境内责任人（EU Responsible Person）信息、品名/型号/批次号、必要的安全警告语与图标；适用产品同时需附带 CE 标识。资料不足的商品可被成员国市场监管部门下架、罚款，并触发 DSA（Regulation (EU) 2022/2065）项下平台连带责任——依据 DSA Art.30，平台不得允许交易者信息不完整的产品上架。AE 已于 2024 年发布 GPSR 要求（rule.aliexpress.com/rule-channels/36963666/191617880），但在 POP 模式下缺少强管控与有效治理。基于当前 DSA 风险合规要求，需将**平台发货商品的标签合规率提升至 99%** 。POP商家使用3PL（线下发货）受实操层面影响无法做仓内实物检查，需要在声明发货前上传标签实拍图；通过平台审核后，可以继续完成后续发货操作。

**价值：**

  1. 平台对欧盟合规率达成
  2. 3PL-GMV合规前提下最大限度保留



# 2、时间节奏

2.1、项目范围：POP跨境（欧盟订单）- 不含半托管

2.2、AE卖家工作台上线时间：灰测时间：9.2开始，9.14全量

2.3、ISV灰测逻辑：

  1. 加白测试，提供商家id联系平台技术支持加白
  2. 加白后商家支持按比例命中抽查订单，由于无法确保一定命中，建议ISV参考文档中提供的参数模版自行模拟测试



2.4、API上线时间（ISV可以正式调用的时间）：9.9

2.5、**ISV期望上线时间：10.15**

2.5、ISV不改造对商家的具体影响：当前ISV与发货台声发隔离，即未完成改造前不影响声发；但10.15后会取消隔离，ISV链路的合规校验也会开始卡控，不改造或改造未完成将影响声明发货

# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_链路图3_1789024839095__0VHb.png)

## 3.2 API介绍

### **3.2.1API列表清单**

**序号**|  分类| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---|---  
**1**|  交易| 新版交易订单详情查询| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 新增抽检标识子单的extend_map 新增字段"croInsp" , 如果返回了这个key说明是抽检子订单  
**2**|  合规| 上传合规检查信息-自动审核| aliexpress.trade.compliance.order.aicheck| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.aicheck](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.aicheck)| 新增接口  
**3**|  上传合规检查信息-人工审核| aliexpress.trade.compliance.order.manualcheck| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.manualcheck](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.manualcheck)| 新增接口  
**4**|  批量查询交易单合规检查信息| aliexpress.trade.compliance.order.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.query](https://open.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.compliance.order.query)| 新增接口  
**5**|  物流| 发货订单应发信息查询| aliexpress.asf.seller.cb.fulfillment.info.get| [https://open.aliexpress.com/doc/api.htm?#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST)| 新增接口  
  
### **3.2.2API详情介绍**

#### **3.2.2.1新版交易订单详情查询**

**接口地址** ：aliexpress.trade.new.redefining.findorderbyid

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1788937243034__FcZT.png)

**改动点：**

子单的extend_map 是一个json格式的字符串，解析出来后，如果包含 "croInsp" 这个key, 说明是抽检子订单

**示例：**

extend_map 字段样例

{\"rs\":\"{\\\\\"s_c_d\\\\\":{\\\\\"timeoutType\\\\\":96,\\\\\"newGood\\\\\":true,\\\\\"qualifiedTime\\\\\":1788870837710}}\",\"siteLanguage\":\"en_US\",\**"croInsp\":\"{\\\\\"dsaHit\\\\\":1,\\\\\"packImgReq\\\\\":1,\\\\\"itemImgReq\\\\\":1}\** ",\"hscode\":\"8504409590\",\"sendGoodsCountryCode\":\"CN\",\"length\":\"8\",\"width\":\"8\",\"already_taxed\":\"true\",\"weight\":\"8.000\",\"wc\":\"ae_marketplace\",\"seller_sku_package_info\":\"{\\\\\"length\\\\\":1.0,\\\\\"width\\\\\":1.0,\\\\\"weight\\\\\":1.0,\\\\\"height\\\\\":1.0}\",\"height\":\"8\"}

#### **3.2.2.2****发货订单应发信息查询**

入参交易单号：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1788937274916__45d3.png)

入参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"trade_order_id": 1122619820016440

}

出参示例：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"errorCode": null,

"errorMessage": null,

"success": true,

"data": {

"tradeOrderId": 123456789, //订单id

// 其他信息

"brazilNfeInvoiceReview": {

"invoiceRequired": true,

"allowShipWhenReviewNotPassed": false,

"reviewStatus": "PASSED",

"reviewFailReason": null

},

// 审核信息结果

"complianceInfoDTOList": [

{

// 交易子单ID

"tradeOrderLineId": "9876543210",

// 审核状态

"complianceReviewResult": "PASSED",

// 是否需要上传审核

"dsaHit": false,

// 包装图

"packImgReq": true,

// 本地图

"itemImgReq": true

},

{

"tradeOrderLineId": "9876543211",

"complianceReviewResult": "REVIEWING",

/*** 

complianceReviewResult 审核结果

INIT:待合规检查

IN_REVIEW:合规检查中

FAILED:合规检查失败

PASSED:合规检查通过

ALL_PASSED:所有含 dsaHit=1 的子单审核结果均为 PASSED

*/

}

]

}

}

#### **3.2.2.3****批量查询交易单合规检查信息**

可查询单个交易主单下，多个交易子单的合规检查结果

**接口地址：** aliexpress.trade.compliance.order.query

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1788943591642__h6Ls.png)

**入参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| ["1122488990056440", "1122488990066440"]| 交易子单 id 列表  
  
**出参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
msg| String| 必须| "SUCCESS"| 状态信息  
code| String| 必须| "200"| 状态码  
success| Boolean| 必须| true| 是否成功  
data| Object[]| 必须|   
| 合规检查信息  
data->can_appeal| Boolean| 必须| false| 是否可人工申诉  
data->child_trade_order_id| String| 必须| "1122488990056440"| 交易子单 id  
data->audit_history| Object[]| 必须|   
| 审核历史列表  
data->audit_history->audit_time| Long| 必须| 1787809020000| 审核完成时间，Unix 毫秒时间戳；审核中为空  
data->audit_history->audit_submit_time| Long| 必须| 1787801744000| 提交审核时间，Unix 毫秒时间戳  
data->audit_history->audit_status| String| 必须| "PASS"| 审核状态：AUDITING / PASS / REJECT  
data->audit_history->audit_type| String| 必须| "MANUAL_AUDIT"| 审核类型：AI_AUDIT / MANUAL_AUDIT  
data->audit_history->package_images| String[]| 必须| [""]| 上传的外包装图片列表  
data->audit_history->item_images| String[]| 必须| [""]| 上传的本体图片列表  
data->audit_history->rejectReason| String| 必须| 制造商地址缺失；欧盟负责人名称缺失等| 审核拒绝原因；非 REJECT 状态为空@郭宇翔(洛羽) 示例  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"msg": "SUCCESS",

"code": "200",

"data": [

{

"can_appeal": false,

"child_trade_order_id": "1122488990056440",

"audit_history": [

{

"audit_time": 1787809020000,

"audit_submit_time": 1787801744000,

"package_images": {

"string": [

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/Saac20002c4674ec39a68c6a9b69968150_2082f.png?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=PPhZiZ2cqy8jOgVU%2FujYa1PYaX4%3D"

]

},

"item_images": {},

"audit_status": "PASS",

"audit_type": "MANUAL_AUDIT"

},

{

"audit_time": 1787885760000,

"audit_submit_time": 1787885384000,

"package_images": {

"string": [

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/Se2a9f11e04da451c8934a1ead74acb18B_84010.jpg?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=SY5D6L1D5zM5Iv5R6HMnwa8UQGU%3D"

]

},

"item_images": {},

"audit_status": "PASS",

"audit_type": "MANUAL_AUDIT"

}

]

},

{

"can_appeal": false,

"child_trade_order_id": "1122488990066440",

"audit_history": [

{

"audit_time": 1787809020000,

"audit_submit_time": 1787801769000,

"package_images": {

"string": [

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/S7030058fa7564a4f9554c360579a2cf1b_c1ee8.jpg?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=ZT1DByABuAAJ50T8B%2Bf2g07Os0k%3D"

]

},

"item_images": {},

"audit_status": "PASS",

"audit_type": "MANUAL_AUDIT"

},

{

"audit_time": 1787885940000,

"audit_submit_time": 1787885593000,

"package_images": {

"string": [

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/S5512bcefe97448fc889c0a6b2c40c6d9l_cb8f7.png?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=GfLRlrgvaA9IX9D%2FXq1IGZq9V%2B4%3D",

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/S8716a1f7b3984608962b31dd78d5088bp_ff08b.png?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=cgRZHcct%2Bm7SqInx1jBCkT5Gp0I%3D",

"http://aidc-logistics-store-sg.oss-ap-southeast-1.aliyuncs.com/Saa9cda9445b1494e8c0a3104138e42daF_61ab1.jpg?Expires=1788177453&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=bTPGXoiIMzldBpa5GFmeiXZf16c%3D"

]

},

"item_images": {},

"audit_status": "PASS",

"audit_type": "MANUAL_AUDIT"

}

]

}

}

],

"success": true,

"request_id": "21413fbb17881768533952444",

"_trace_id_": "2166039b17881768532308623e1a66"

}

#### **3.2.2.4****上传合规检查信息-自动审核**

**接口地址：** aliexpress.trade.compliance.order.aicheck

在物流发货节点，如果订单要求进行合规信息检查，则使用该接口可进行自动审核（AI检）形式的检查信息上传。检查信息包括图片的本体图与外包装图。审核结果通过「发货订单应发信息查询接」口获取

上传前可使用 aliexpress.photobank.redefining.uploadimageforsdk 将图片转为 URL 传入。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1788937298521__kVDb.png)

**入参说明：**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
item_id| String| 必须| "1005002391434325"| 商品 id  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| "1122591710026440"| 交易子单 id  
item_image_urls| String[]| 必须| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D)"]| 商品本体图列表  
package_image_urls| String[]| 必须| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D)","[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D)"]| 商品外包装图列表  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"msg": "SUCCESS",

"code": "200",

"data": null

"success": true

}

{

"msg": "交易子单ID不能为空",

"code": "400",

"data": null

"success": true

}

#### **3.2.2.5****上传合规检查信息-人工审核**

在物流发货节点，如果交易子单至少有一次不通过的自动审核，则可以进行人工审核（是否可进行人工审核在审核信息接口有返回，人工审核只能进行一次）。人工审核超时会有兜底处理，时效性会基于上线后的运行情况来定。审核结果通过「发货订单应发信息查询接」口获取

上传前可使用 aliexpress.photobank.redefining.uploadimageforsdk 将图片转为 URL 传入。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1788937397662__7lFd.png)

**入参说明**

**字段名**| **类型**| **必须**| **示例值**| **描述**  
---|---|---|---|---  
item_id| String| 必须| "1005002391434325"| 商品 id  
trade_order_id| String| 必须| "1122591710016440"| 交易主单 id  
child_trade_order_id| String| 必须| "1122591710026440"| 交易子单 id  
item_image_urls| String[]| 可选| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_Q8K4.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=B0skev891wm%2BulF%2FUGxY0lKH21s%3D)"]| 商品本体图列表，传了则会直接使用，不传会默认使用最近一次审核不通过的审核记录的图片  
package_image_urls| String[]| 可选| ["[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_25oZ.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=o31Q3o811m2eHvqmS%2FAiVA4sjkc%3D)","[https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D](https://aidc-logistic-tmf.oss-cn-beijing.aliyuncs.com/dsaPkgImages/OSS_AP00837384593011_26Gs.jpeg?Expires=2419307211&OSSAccessKeyId=LTAI4Fh6KKLt4QuqBgdv8DKk&Signature=jTAQWSXMW5HEVvtlosczVb3IS2w%3D)"]| 商品外包装图列表，传了则会直接使用，不传会默认使用最近一次审核不通过的审核记录的图片  
appeal_text| String| 必须| "xxxx"| 人工审核可以输入文本内容，字符长度不超过1000  
  
PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"msg": "SUCCESS",

"code": "200",

"data": null

"success": true

}

{

"msg": "申诉文本最多1000字",

"code": "400",

"data": null

"success": true

}

### **3.2.3 接口错误码**

提交机审/人审的错误码：

**错误码**| **错误信息**| **描述**  
---|---|---  
400| 交易主单ID不能为空| 参数校验  
交易子单ID不能为空| 参数校验  
商品ID不能为空| 参数校验  
未获取到商家ID，请确认已正确授权| 参数校验，未正常授权  
缺少必需的外包装图片| 参数校验  
缺少必需的商品本体图片| 参数校验  
申诉文本最多1000字| 参数校验  
存在进行中的人工审核任务| 有人工审核任务在进行中，拒绝提交机审  
当前审核状态不允许申诉| 存在机审不通过的审核任务才可以进行人审  
500| 审核受理失败| 审核服务内部错误，预期之外的错误，反馈排查
