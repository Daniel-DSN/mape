# [Urgent] Platform Calls on ISV Partners to Provide "Product Qualification Compliance" Solutions for Sellers

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1444
- **Section**: All Announcements
- **docId**: 1444
- **Author**: WB855413
- **Last modified**: 2023-11-03 14:29:18
- **Views**: 5306

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、业务背景

  


按照欧盟DSA方案，所有销往欧盟商家必须要满足欧盟商品资质要求，需要有标签和相关的证书报告。若没有按照相关要求在12月15日前完成资料提交，则平台将屏蔽相关欧向商品。

  


欧洲市场历来是商家的重点市场，该政策对商家影响极大，目前平台已经通过多渠道对商家进行提醒。**因涉及全量的销往欧盟的商家，而绝大多数商家都有使用ERP软件的习惯，故平台希望各ISV伙伴积极响应平台号召为商家开发相关软件功能，帮助商家尽快完成合规相关操作，避免生意流失。**

#   


#  二、ISV伙伴需要完成如下功能开发

##   


## （一）开发标签合规小工具

### 1、适用对象

ISV伙伴可以根据自身业务发展情况选择是否需要为应用下商家开发相关功能

###   


### 2、具体功能描述

提供给到商家使用，商家可以借助该工具实现输入商品信息自动生成标签的能力

（1） ISV伙伴仅需要开发标签工具，帮助商家实现输入自己的商品信息，即可生成一张标签图，针对商家将标签打印到商品上或者商品包装上，将实拍图上传到平台的步骤完全依赖商家自己线下完成，ISV不用对后续的流程进行投入和开发。

（2） ISV伙伴无需通过接口帮助商家进行回传，商家提交资质环节完全由商家自己通过速卖通商家后台或者ERP的商品编辑的入口提交。

（3）标签小工具demo及要求如下

  


**示例：**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1698992767869__cUA2.png)

  


实际生成标签如下图：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1698992781056__36X5.png)

###   


### 3、特殊说明-标签-标识和类目映射关系说明

1）标签生成工具商家点击使用前需要先输入或者选择一级类目名称；

2）一级类目确认后，在选择logo标识时只能选择该类目映射的标识，其他的标识置灰或者不展示；

3）类目与标识的映射关系见下表

类目后面登记的标识，均为该类目可选择的标识但都不是必选，标识文档见下方word文件；重点提示：

  1. 此标签映射关系仅针对欧盟，因此标签工具建议暂时命名为欧盟标签生成小工具；
  2. 该类目映射关系非准确的与商品资质映射的关系，因此商家需要根据实际的商品资质情况选择对应的标识，商家自己对标识选择的真实性和准确性负责，ISV需要有类似的免责声明；
  3. 下方类目映射关系仅为部分标识可使用模板生成的类目，并非全部的管控类目；
  4. 具体的类目标识要求，如果产品支持tips查看链接，可以插入速卖通标签规则链接，给到商家指引：<https://rule.aliexpress.com/rule-channels/36963666/131469650>



  


**常见图标一览表**

**序号**| **Logo名称**| **符号**| **官网链接/标准名称**|   
  
---|---|---|---|---  
1| CE| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1698992807829__FSKn.png)| CE：| **<https://single-market-economy.ec.europa.eu/single-market/ce-marking_en>**  
2| 欧盟WEEE标识（电子电气产品）| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1698992820329__wctx.png)| WEEE指令：| **<https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32012L0019>**  
3| 欧盟外包装环保回收标识| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1698992834393__ZiTM.png)| 来自AliExpress| **<https://rule.aliexpress.com/rule-channels/36963666/131469650?spm=a2g3p.36963666.0.0.685d783fYNfpgq>**  
4| 杯叉标识| （FCM产品）| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1698992844908__tAjy.png)| Regulation (EC) No 1935/2004  
  
  


**标签-类目映射关系**

category_level1_name| 类目认证logo标识映射|   
|   
|   
  
---|---|---|---|---  
  
| 1| 2| 3| 4  
Beauty & Health| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Home Appliances| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识| 杯叉标识（FCM产品）  
Mother & Kids| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识| 杯叉标识（FCM产品）  
Phones & Telecommunications| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Computer & Office| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Security & Protection| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Consumer Electronics| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Home & Garden| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识| 杯叉标识（FCM产品）  
Home Improvement| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Office & School Supplies| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Sports & Entertainment| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Tools| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Watches| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
Toys & Hobbies| CE| 欧盟WEEE标识（电子电气产品）| 欧盟外包装环保回收标识|   
  
  
### 

### 4、商家咨询引导

关于标签小工具，商家的咨询大家可按照下述的文案进行引导提示：关于类目标签问题，如您有疑问，请通过平台官方客服”小何“进行咨询，咨询链接：[链接](https://h5-global.alimebot.aliexpress.com/intl/index.htm?from=pofnnHzQou&hcAppId=1256&hcFromCode=vCRvWPRhl&hcSessionId=26-1256-98bc4115-2356-4a0b-b369-2e20877e2980&spm=service_hall.24220302.c_kzp4px5f.id_ksyf7p6o&region=US)

##   


## （二）新发品和老品编辑时增加弹窗提醒

###   


### 1、适用对象

此功能适用于**使用商品发布和编辑接口的商用开发者** ，商家自研开发者可以根据自身业务发展决定是否需要开发相关功能。

###   


### 2、具体功能描述

（1）在商家发品时候（包含首次发品及对已有商品编辑）进行合规资质**弹窗提醒，****弹窗的逻辑是在物流模板设置有ship to欧盟+英国的，页面展示弹窗，需要商家点击关闭弹窗。**

（国家范围： 'AT','BE','BG','CY','CZ','DE','DK','EE','ES','FI','FR','GR','HR','HU','IE','IS','IT','LI','LT','LU','LV','MT','NL','NO','PL','PT','RO','SE','SI','SK' 'GB')

（2）弹窗提醒文案

如您的商品售往欧盟地区，您需要确保商品已提交欧盟合规资质，否则您的商品将会在欧盟市场被屏蔽。

注意：此功能仅提醒，而非阻断发品，商家点击弹窗的”确认“（或点”×“）即可关闭继续发品。

  


示例图：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1698992900960__SH3L.png)

（3）可引导商家向平台咨询

如果商家有咨询，可以在页面透出卖家工作台资质中心的链接，引导商家向平台进行咨询，跳转链接<https://csp.aliexpress.com/apps/qualification/diagnosis?channelId=2001>

  


示例图：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_8_1698992912570__Li22.png)

#   


# 三、问题咨询通道

  


如您对以上内容有任何问题，可以加入钉群向合规小二情风进行咨询

钉钉群号：**37285021326**

钉钉群二维码：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_9_1698992926132__D4Y8.png)
