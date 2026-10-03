# Choice Service——Product Pre-selected

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1553
- **Section**: All Announcements
- **docId**: 1553
- **Author**: WB855413
- **Last modified**: 2024-01-11 11:13:45
- **Views**: 5642

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、业务背景及价值

  


为保障用户的物流时效体验，平台于2023年12月25日发布《美国站点履约时效全面提升计划》公告，为保障用户下单后货物更快发送，商家的发货时效要求从72小时调整为48小时；为保障用户更快收到货物，计划于北京时间2024年2月19日美国下线经济线路；

为避免经济线路下线影响美向销量，鼓励商家商品加入美国半托管计划，为了商家更便捷地加入半托管，以经济线路的优惠价格享受标准线路的服务，平台已于2024年1月5日上线了半托管商品预报名的功能，2月19日未完成加入半托管的POP商品，将无法符合平台推广的策略。

鉴于以上背景，商家必须在节点前完成商品报名，其中操作商品预存信息严重耗费商家时间精力，固开放平台号召所有相关ISV伙伴能够在平台1月15日发布API后快速开发相关功能，以降低商家操作费力度，避免超期无法报名导致的一些列不良影响。

  


具体参考官方公告

1、卖家工作台2023年12月25日公告

https://csp.aliexpress.com/apps/message/detail/v1?spm=5261.26073472.0.0.3c7c4edfzk4NT6&msgId=12421&language=zh_CN&gmtCreate=1703473421291&categoryId=9999&subCategoryId=9999

2、卖家工作台2024年1月8日公告

https://csp.ali为保证消费者体验一致性，2月19日未完成加入半托管的POP商品，平台的推荐流量获取会受到影响。express.com/apps/message/detail/v1?spm=5261.26073472.0.0.3c7c4edfzk4NT6&msgId=12465&language=zh_CN&gmtCreate=1704680919295&categoryId=9999&subCategoryId=9999

#   


# 二、API改动点与授权

注意：API预计在1月15日上线，现阶段您可以根据本文档进行系统框架设计以及测试账号申请等其他相关准备工作。

##   


## 1、商品API列表

序号| API名称| path| url| 改动点|   
  
---|---|---|---|---|---  
1| 半托管待预存商品列表| aliexpress.pop.choice.products.list| https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.products.list&methodType=GET| 历史api| 入参joined_product_tab历史支持joined，本期新增支持pre_selected，joined代表查询已加入半托管商品列表，pre_selected代表查询可预存半托管商品列表  
2| 半托管已预存商品列表| aliexpress.pop.choice.collected.products.list| https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.collected.products.list&methodType=GET| 新api，查询已填写的预存信息|   
  
3| 商品半托管预存信息查询| aliexpress.pop.choice.pre.product.query| https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.pre.product.query&methodType=GET/POST| 新api，查询商品已填写的预存信息|   
  
4| 商品半托管预存信息提交| aliexpress.pop.choice.pre.product.submit| https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.pre.product.submit&methodType=GET/POST| 新api，保存商品填写好的预存信息|   
  
5| 取消半托管商品预约| aliexpress.pop.choice.pre.product.cancel| 待补充| 新api，商品取消预约（上线时间待定）|   
  
  
###   


### 商品已预存商品列表

出入参和半查询半托管已加入商品列表查询接口的基本一致

https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.products.list&methodType=GET

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1704942252650__LuZT.png)

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1704942268176__em7o.png)

### 商品预存信息查询

出入参和半托管商品详情查询接口的基本一致

https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.query&methodType=GET/POST

###   


### 商品预存信息提交

出入参和半托管商品编辑接口的基本一致

https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.edit&methodType=GET/POST

注意点：本期不支持更改参与的国家列表

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1704942306415__A7Nn.png)

对应的API权限组：

全球速卖通-商品管理

##   


## 2、授权须知

若ISV服务仍在有效期内，AE商家在升级到CSP后，AE、CSP、Miravia、全托管、半托管店铺可使用同一个授权token，数据授权依据账号升级协议中数据授权条款。

AE商家升级到CSP后或者商家新注册CSP账号后，新购买ISV服务，可应用于AE、CSP、Miravia、全托管店铺多个店铺，数据授权仍按原AE服务市场授权链路。

半托管是在POP店铺的基础上升级而来的，目前需要商家联系小二入驻半托管。店铺升级成功之后再调用global.seller.relation.query 接口可以查询到对应的半托管店铺的业务类型：POP_CHOICE

## ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1704942326465__ounj.png)

## 3、待预约商品预存流程

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1704942809455__OdMm.png)

## 4、已预存商品编辑预存信息流程

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1704942822418__783B.png)

#   


# 三、卖家测试账号申请流程及使用规范

# （仅限商用开发者，商家自研请勿申请）

## 1、特别注意事项：

1\. 目前速卖通的卖家测试账号分为普通测试账号、含半托管权限的普通测试账号、全托管服务测试账号。这三类卖家测试账号，都仅限商用开发者申请（企业ERP，商品管理，物流管理，客户管理，营销管理，订单管理，客服管理），不开放给商家自研系统或者其他类型的用户。

2\. 每个商用开发者只能申请一个普通测试账号和一个全托管服务测试账号。（各自最多只能申请一个账号，但可以同时申请普通测试账号和全托管服务测试账号）。

3\. 申请半托管权限的测试账号是基于普通测试账号进行申请，申请后是在原本的普通测试账号上新增半托管业务权限。

4\. 申请全托管服务测试账号不能在普通测试账号基础上升级，需另外注册一个全托管账号。

5\. 优先使用与商用开发者同主体同法人的卖家账号申请为普通测试账号和全托管服务测试账号。如若遇到同主体同法人的卖家账号下6个店铺名额已满，无法再申请测试账号的特殊情况，允许主体不同但同法人的企业申请普通测试账号和全托管服务测试账号。但必须在申请邮件中进行确认。

6\. 普通测试账号和全托管服务测试账号的开通有效期都是一年。账号过期后如需续签，需要重新按下文要求发申请邮件，然后再走一遍申请流程。申请审批通过后，新的账号有效期仍然是一年。请注意：账号过期有二种表现：

（1） 测试账号登陆后，显示账号暂时不可用，如下：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1704942380456__J2sg.png)

（2） 测试账号登陆后，经营大类过期。表现为：测试店铺的商品类目无法选择。

##   


## 2、三类测试账号通用规则：

### 2.1、测试账号使用规范

测试账号仅供测试使用，请遵守以下规范：

如因不当使用测试帐号，影响正常买卖家体验，或对平台造成其他恶劣影响，ISV公司需承担全部责任，包括但不仅限于因此所带来的平台资损。

在任何情况下，平台均会对该测试店铺下可能产生的交易纠纷判为商家全责，且不会进行任何可能的平台赔付。

### 2.2、测试账号允许的操作

#### 账号管理

  1. 仅限商用开发者自己使用，不允许泄露账号、密码给其他人。如果有相关员工离职等可能泄露密码的情况，请及时修改密码。
  2. 不允许给真实的买家留言和发邮件，可以给自己创建的买家账号留言和发邮件



#### 发布商品

  1. 商品标题必须有test only, not for sale等免责声明。
  2. 发布商品时不允许包含违禁词语、色情、政治宗教倾向等文字或图片。
  3. 为避免真实买家下单，发布商品时价格填写非常大的金额（超过100,000美元），如果需要下单测试可以在下单后调整价格至0.01后支付。
  4. 商品关键词，不要使用热搜词汇，如nike、iphone、dress等。



#### 营销活动

  1. 为避免真实买家下单，不允许创建优惠额度较大的店铺营销活动进行测试，例如：满199-198，95% OFF等类似的满减或折扣。建议店铺满减的杠杆为1:50以上，店铺折扣的范围为5%-20% OFF。



#   


# 四、半托管测试账号申请

## 1、整体说明

半托管业务基于正常平台商家店铺（商家自运营店铺）进行升级，如您已有普通测试账号，则无需单独申请测试账号，仅申请 _半托管业务权限_ 即可；如您还没有普通测试账号，请先申请普通测试账号；

【重要提示】

1.目前只支持商用开发者申请半托管测试账号；

2.最多允许申请一家半托管店铺测试账号；

3.半托管业务基于平台商家店铺升级，当前除申请相关店铺/商品权限外，暂时不需要进行其他额外的申请；

4.强烈建议使用chrome、firefox edge浏览器，如果用了其他浏览器出现问题，建议先切换以上浏览器试试；

##   


## 2、申请权限

半托管业务当前仅开放资质申请、商品发布及发货相关服务，使用注册普通测试账号的绑定邮箱发送申请邮件到AE开放平台技术支持邮箱（aeop-support@aliexpress.com），申请开通半托管业务权限；邮件标题为“【申请商用开发者普通测试账号开通半托管业务】- XXX”，其中XXX为应用名称。

邮件内容格式如下：

1.企业名称；

2.AE应用appkey：

3.应用名称；

4.速卖通开放平台的应用信息截图证明：

5.测试账号的店铺信息截图；

6.您需要开通半托管的商家ID；

7.您需要开通半托管的商品ID，如有附件请在此处标明“见邮件附件”，同时在附件中请标明商品ID列；【为避免命中管控类目，开通半托管的商品请不要选择带磁带电类目，不要特货类目，建议优先选择汽摩配或者鞋子类目】

注意：我们将会核实您提供的appkey、企业和应用名称、发件人邮箱、商家ID、商品ID是否正确且有授权关系，如果出现如：发件人邮箱不是普通测试账号、发件人邮箱和商家ID不是对应关系、提供的商品ID不属于申请店铺等情况时，我们将无法正常处理您的申请邮件；

关于邮件内容的注意事项：

1、企业名称：请填写已经入驻过速卖通开放平台对应的企业名称。

2、AE应用appkey：已有appkey的填写对应的appkey。如果没有appkey的请先申请到对应的应用再进行申请：应用申请流程。

3、应用名称：请填写已经申请到的应用的名称（不清楚自己应用名称的，请前往应用管理页面进行查看）。

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/523ae83e-93f8-405c-9ef8-4a0e3dbc688a.png)

4、速卖通开放平台的应用信息截图证明：登录速卖通开放平台，进入应用控制台，提供类似如下的应用证明截图（证明该应用确实是ISV自家的应用）：

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/59ef6496-87ec-467d-a7d1-90bb3dc6324e.png)

6、需要开通半托管的商家ID：商家ID需要与发送申请邮件的邮箱是对应关系；

7、需要开通半托管的商品ID：商品ID需要与前面的商家ID为对应关系，在商家后台的商品管理模块可以获取商品ID。【为避免命中管控类目，开通半托管的商品请不要选择带磁带电类目，不要特货类目，建议优先选择汽摩配或者鞋子类目】

##   


## 3、开通权限

### 3.1商家权限申请

收到邮件后，我们将在7个工作日内为您开通半托管升级入口，我们将邮件回复您，您收到回复邮件后，请登陆申请账号的对应商家工作台后台，查询以下功能：

菜单路径：商家工作台-店铺-半托管；

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/7b2117ef-a780-4780-849c-f0339e425e50.png)

点击“我要开通”，签署半托管服务协议；

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/f9b89811-46d1-4170-8df2-a5d72b263f7c.png)

请按照要求完成页面上的事项。完成jit的考试和jit仓库绑定。

全部事项为“已完成”时，可点击下方“立即开通”按钮，查看到提示后即证明半托管商家权限申请完成；

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/825e3025-b60a-4f81-8bd1-3150f4cd5fb5.png)

### 3.2商品权限申请

我们会根据您在邮件中提供的商品ID开通商品权限申请入口；

在商家申请完成一个工作日之内，您可以在商品管理左上角查看到申请入口：

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/f05406fa-ba5b-430a-8595-6cc6216edda9.png)

点击进入后，您可以在新打开的列表中查看到您邮件中申请的商品已进入“可加入商品”Tab；

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/983aabd1-38ba-4e45-8b41-03c787fbe852.png)

点击操作列“预约加入”按钮，商品增加半托管授权，请维护好半托管物流、价格、库存信息。由于重量和尺寸是会影响实际的运费，建议重量都填写 0.001。 尺寸都填写 0.01。 商品价格都填写0.01，之后再计算运费和零售价

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/20d0edda-4514-40ee-b4f5-ba144f8df24d.png)预约成功之后会在“已预约商品”列表展示。

#   


# 五、问题咨询渠道

## 1、开放平台工单

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/7f4b4580-982f-4946-ade9-83e601150827.png)

##   


## 2、钉钉交流群

  


入群请备注“姓名+APPKEY+手机号” 

开发者钉钉群号： 64655003402

开发者钉钉群二维码：

![](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/8K4nyRkNMzeoqLbj/img/828aea83-e7a7-4209-af08-bc5b267a3b43.png)
