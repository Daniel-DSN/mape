# GPSR合规-ISV技术方案-V1.0

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1697
- **Section**: All Announcements
- **docId**: 1697
- **Author**: WB01077531
- **Last modified**: 2024-09-20 11:05:43
- **Views**: 6918

---

GPSR合规-ISV技术方案-V1.0

---

## 中文原文

# 一、业务背景

  


欧盟新颁布的《通用产品安全法规》（[GPSR](https://commission.europa.eu/business-economy-euro/product-safety-and-requirements/product-safety/general-product-safety-regulation_en) \- General Product Safety Regulation）将于2024年12月13日正式实施，要求卖向欧盟和英国的商品需要具备符合法规要求的欧盟责任人和制造商等信息，且欧盟责任人、制造商和商品其他信息（如型号/批号/序列号，警示语等）需要展示在商品实物标签中。

  


除了部分特殊品类外，平台全量实物商品均需满足GPSR合规要求，涉及绝大多数叶子类目，对商家影响极大。

针对未按照法规要求完成合规（提交欧盟责任人和制造商信息、完成商品绑定、打印实物标签并拍照上传）的商品，平台预计将于9月中旬开始陆续执行屏蔽管控（12月1日前全部完成）。

鉴于合规商品较少，对于商家而言时间紧迫，急需ISV伙伴开发相关批量处理能力帮助商家快速完成合规认证。

  


实物标签示例：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1725006700902__wg8Q.png)

  


**项目范围：POP，半托管，全托管，海外托管**

#   


#   


二、需求概要

##   


## 1、需求简介

  1. 商家后台新增欧代和制造商信息采集和管理模块同时已接入风控审核推送送审任务；--已上线
  2. 商品管理页面新增欧代和制造商（需审核通过）批量绑定商品的能力（支持可筛选品牌的商品后进行关联）；--已上线
  3. 商品资质中心新增POP商品标签打印能力，可支持按照SKU维度生成商品标签PDF文件--已上线



##   


  


## 2、具体各个域需求列表

  


**各域开放API明细**

  


**1、商家域**

  1. **需求明细**
  2. 商家后台是否开发：是
  3. 商家后台上线时间：801
  4. API上线时间：801



产品域  
| 需求概览  
| 需求明细  
| 商家后台demo  
---|---|---|---  
商家域  
  
  
| 新增制造商和欧代信息采集和管理模块同时需要接入CRO风控审核，推送审核任务；  
| 1.商家域提供给ISV（API接口），支持ERP后台可读取审核通过的制造商和欧代的信息；  
| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1725006884797__LhpI.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1725006893062__jxZr.png)  
  
  
  


  


  


  1. **技术对接接口**



序号  
| API名称  
| path  
| url  
| 改动点  
| API-类目  
  
---|---|---|---|---|---  
1  
| 欧盟责任人列表  
| aliexpress.merchant.msr.list  
| [https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.msr.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.msr.list&methodType=GET/POST)  
| 新API  
| AE-商家  
  
2  
| 查询欧盟责任人详情  
| aliexpress.merchant.msr.detail  
| [https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.msr.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.msr.detail&methodType=GET/POST)  
| 新API  
| AE-商家  
  
3  
| 查询品牌制造商列表  
| aliexpress.merchant.manufacture.list  
| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193495.0.0.1f286ec6Li43fF#/api?cid=20895&path=global.manufacture.list&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0c37KwDW#/api?cid=20895&path=aliexpress.merchant.manufacture.list&methodType=GET/POST)  
| 新API  
| AE-商家  
  
4  
| 查询品牌制造商详情  
| aliexpress.merchant.manufacture.detail  
| [https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.manufacture.detail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20895&path=aliexpress.merchant.manufacture.detail&methodType=GET/POST)  
| 新API  
| AE-商家  
  
  
  


  


**2、商品域**

  1. **需求明细**
  2. 商家后台是否开发：是
  3. 商家后台上线时间：801
  4. API上线时间：801



产品域  
| 需求概览  
| 需求明细  
| 商家后台demo  
---|---|---|---  
商品域  
| 商品管理页面新增欧代和制造商（审核通过的）批量绑定商品的能力（支持可筛选品牌的商品后进行关联）  
| 1.增加按照“品牌”维度筛选商品的能力；2.增加批量勾选商品后，批量绑定欧盟责任人和制造商的能力；3.欧盟责任人和制造商批量绑定时支持筛选全部已通过的信息，商家可选择绑定哪个欧代或者制造商；整体能力与商家和后台保持一致  
| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1725007068923__oFJY.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1725007076864__3yUA.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1725007093748__mdRg.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1725007085957__A0Zf.png)  
  
  


  


  


  1. **技术对接接口**



序号  
| API名称  
| path  
| url  
| 改动点  
| API-类目  
  
---|---|---|---|---|---  
1  
| 关联品牌制造商信息  
| aliexpress.product.bind.brandmanufacturer  
| [https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.bind.brandmanufacturer&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.bind.brandmanufacturer&methodType=GET/POST)  
| 新api  
| AE-商品  
  
2| 商品编辑关联欧盟责任人| /| /| 各业务的商品编辑api，无变更| AE-商品  
  
  


  


  


**3、供应链/风控域**

  1. **需求明细**
  2. 商家后台是否开发：是
  3. 商家后台上线时间：813
  4. API上线时间：813



产品域  
| 需求概览  
| 需求明细  
| 商家后台demo示例  
---|---|---|---  
供应链/风控域  
| 商品资质中心POP标签打印能力开放对应接口给isv调用，支持ERP后台复用pop标签打印工具，可以BYSKU维度生成标签pdf文件（支持打印和下载）  
| 1.供应链/风控域开放pop标签产品api接口给ISV调用；**（BYSKU维度）**  
| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1725007285732__eQbK.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1725007292914__woBv.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1725007301741__FCsv.png)![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1725007309786__QyAk.png)  
2.ISV侧需要按照POP标签模板将接口读取到的信息组合成标签模板，生成电子版商品标签，支持ERP后台打印和下载；  
  
  
  


  


  


  1. **技术对接接口****（本次新增仅支持POP商品，全半托原来的接口不用做任何的改动）**



序号  
| API名称  
| path  
| url  
| 改动点  
|   
  
  
---|---|---|---|---|---  
1  
| 商家ERP系统商品标签打印  
| aliexpress.ascp.item.tagPrint  
| aliexpress.ascp.item.tagPrint  
| 新API  
|   
  
  
  
  


  


  


###### 3.1ERP系统商品标签打印

  


接口路径： aliexpress.ascp.item.tagPrint

文档地址：[https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.tagPrint&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.item.tagPrint&methodType=GET/POST)

  


入参：

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"item_id":1234, // 商品id 必传

"sku_id":1234, // skuid 必传

"print_template_size":"60_30",// 选中的纸张类型 60_30 OR 60_60 必传。 60_60场景下默认打商品标签和品类标签

"merchant_code": "AEGDCHAIN", // 商家租户编码 AEGDCHAIN 必传

"scene_list":[1,2], //打印场景：1、商品标签 2、品类标签。 必传

"replica_count":1, // 重复次数 必传 上限2000；

"feature_map": {} // 扩展字段 非必传

}

  


  


示例：

1、60_30 只打品类标签

{

"item_id":1234, // 商品id

"sku_id":1234, // skuid

"print_template_size":"60_30",// 选中的纸张类型 60_30 OR 60_60

"merchant_code": "AEGDCHAIN", // 商家租户编码 AEGDCHAIN

"scene_list":[2], //打印场景：1、商品标签 2、品类标签。

"replica_count":1, // 重复次数

"feature_map": {} // 扩展字段

}

  


﻿﻿﻿2、60_30 只打商品标签

{

"item_id":1234, // 商品id

"sku_id":1234, // skuid

"print_template_size":"60_30",// 选中的纸张类型 60_30 OR 60_60

"merchant_code": "AEGDCHAIN", // 商家租户编码 AEGDCHAIN

"scene_list":[1], //打印场景：1、商品标签 2、品类标签。

"replica_count":1, // 重复次数

"feature_map": {} // 扩展字段

}

  


3、60_30 商品标签+品类标签

{

"item_id":1234, // 商品id

"sku_id":1234, // skuid

"print_template_size":"60_30",// 选中的纸张类型 60_30 OR 60_60

"merchant_code": "AEGDCHAIN", // 商家租户编码 AEGDCHAIN

"scene_list":[1,2], //打印场景：1、商品标签 2、品类标签。

"replica_count":1, // 重复次数

"feature_map": {} // 扩展字段

}

  


出参:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"success":true,

"err_code":null,

"err_message":null,

"data":{

"item_id":1234, // 商品id

"sku_id":1234, // skuid

"url":"https://1234.pdf" //打印单URL

}

}
