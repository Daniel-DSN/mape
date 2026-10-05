# Choice Service——Product & Item ISV Access Document V1.0

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1427
- **Section**: All Announcements
- **docId**: 1427
- **Author**: WB01355117
- **Last modified**: 2025-06-16 14:26:54
- **Views**: 8729

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

# 一、业务背景及价值

  


过去半年来，全托管服务的上线，为速卖通平台带来了快速增长，也让消费者对速卖通前台的“Choice”及“满包邮”产生了深刻的印象。为了满足更多商家对托管服务的多样化需求，速卖通在全托管基础上准备推出“半托管”服务，半托管由平台主要负责覆盖物流仓配管理及逆向退货，帮助更多商家加入Choice，降低运营压力，拓宽市场。

  


平台自8月中下旬起会进行“半托管”招商，届时会有众多商家申请“半托管”，整体服务链路中会产生大量的需求和机会，平台希望ISV生态伙伴加入进来，实现API对接，携手完善“半托管”各项功能，共同帮助商家实现国货出海。

  


**半托管招商手册** ：<https://www.yuque.com/nanmu-krfvm/ge5q5y/mnggk3ry81gggxzi>

#   


# 二、API改动点与授权

  


**注意：API预计在9月26日上线，现阶段您可以根据本文档进行系统框架设计以及测试账号申请等其他相关准备工作。**

##   


##  1、商品API列表

  


API名称| path| url| 改动点| API-类目|   
|   
|   
  
---|---|---|---|---|---|---|---  
1| 半托管已加入商品列表查询| aliexpress.pop.choice.products.list| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.products.list&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.products.list&methodType=GET)| 新api，入参joined_product_tab目前仅支持joined为value，本期仅支持查询已加入半托管商品列表| AE-半托管-商品|   
|   
|   
  
2| 半托管商品详情查询| aliexpress.pop.choice.product.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.product.query&methodType=GET/POST)| 查询半托管商品详情信息| AE-半托管-商品|   
|   
|   
  
3| 商家半托管基本信息查询| aliexpress.pop.choice.info.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.info.query&methodType=GET](https://open.aliexpress.com/doc/api.htm#/api?cid=21439&path=aliexpress.pop.choice.info.query&methodType=GET)| 查询半托管支持的国家列表、以及商家下的半托管支持的JIT仓库列表。| AE-半托管-商品|   
|   
|   
  
4| 半托管商品编辑| aliexpress.pop.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.pop.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.pop.choice.product.edit&methodType=GET/POST)| 已加入半托管商品编辑| AE-半托管-商品|   
|   
|   
  
5| 半托管库存编辑接口| aliexpress.pop.choice.product.stocks.update|   
| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.pop.choice.product.stocks.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.pop.choice.product.stocks.update&methodType=GET/POST)| 编辑半托管商品的库存| AE-半托管-商品|   
|   
  
6| 半托管商品草稿编辑接口| aliexpress.draft.product.edit | [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21439&path=aliexpress.draft.product.edit&methodType=POST)| 半托管商品编辑sku需要分二段提交。| 先提交半托管商品草稿的内容，半托管商品进入草稿状态，再调用半托管的商品编辑接口才能生效。| AE-半托管-商品|   
|   
  
7| POP商品列表查询| aliexpress.postproduct.redefining.findproductinfolistquery| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=20904&path=aliexpress.postproduct.redefining.findproductinfolistquery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=20904&path=aliexpress.postproduct.redefining.findproductinfolistquery&methodType=GET/POST)| 新增商品类型字段，标记出pop商品还是半托管商品。| 商品类型，product_type：| POP： 普通商品， | POP_CHOICE : 半托管商品| AE-商品  
8| POP商品编辑| aliexpress.offer.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)| 无法编辑半托管商品信息（SKU信息、区域价）| AE-商品|   
|   
|   
  
  
  


## 2、货品API列表

序号| API名称| path| URL| 改动点| API-类目|   
|   
  
---|---|---|---|---|---|---|---  
1| AliExpress货品列表查询API| aliexpress.ascp.item.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.query&methodType=GET/POST)| 支持半托管店铺，| biz_type| 半托管新租户id：7668000，兼容老的租户288000| AE-供应链  
2| 货品详情查询| aliexpress.ascp.item.detail| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.detail&methodType=GET)| 支持半托管店铺，| biz_type| 半托管新租户id：7668000，兼容老的租户288000| AE-供应链  
3| AliExpress货品编辑API| aliexpress.ascp.scitem.update| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.scitem.update&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.scitem.update&methodType=POST)| 支持半托管店铺，| biz_type| 半托管新租户id：7668000，兼容老的租户288000| AE-供应链  
4| 货品绑定| aliexpress.ascp.item.bind| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.bind&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.bind&methodType=POST)| 支持半托管店铺，| biz_type| 半托管新租户id：7668000，兼容老的租户288000| AE-供应链  
5| 货品解绑| aliexpress.ascp.item.unBind| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.unBind&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21022&path=aliexpress.ascp.item.unBind&methodType=POST)| 支持半托管店铺，| biz_type| 半托管新租户id：7668000，兼容老的租户288000| AE-供应链  
  
  


**对应的API权限组：**

全球速卖通-供应链-权限包

统一跨境商家工作台-商家基础

**全球速卖通-商品管理**

##   


##  3、授权须知

  


若ISV服务仍在有效期内，AE商家在升级到CSP后，AE、CSP、Miravia、全托管、半托管店铺可使用同一个授权token，数据授权依据账号升级协议中数据授权条款。

  


AE商家升级到CSP后或者商家新注册CSP账号后，新购买ISV服务，可应用于AE、CSP、Miravia、全托管店铺多个店铺，数据授权仍按原AE[服务市场](https://iopadmin-ae.aliexpress-inc.com/admin/index.htm#)授权链路。

  


半托管是在POP店铺的基础上升级而来的，目前需要商家联系小二入驻半托管。店铺升级成功之后再调用[global.seller.relation.query ](https://open.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET)接口可以查询到对应的半托管店铺的业务类型：**POP_CHOICE**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1695785904267__MUHv.png)

##   


##  4、半托管商品编辑流程

## ![](https://intranetproxy.alipay.com/skylark/lark/0/2023/jpeg/95956505/1695620472417-0d7d1ac8-041e-4fd6-aa6e-329ae24b7821.jpeg)

  


## 5、半托管商品新增sku流程

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/jpeg/95956505/1695620498335-0e023b63-e5de-4354-b486-106f45020046.jpeg)

  


#   


# 三、卖家测试账号申请流程及使用规范

**（仅限商用开发者，商家自研请勿申请）**

##   


##  1、特别注意事项：

1\. 目前速卖通的卖家测试账号分为普通测试账号、含半托管权限的普通测试账号、全托管服务测试账号。这三类卖家测试账号，都仅限商用开发者申请（企业ERP，商品管理，物流管理，客户管理，营销管理，订单管理，客服管理），不开放给商家自研系统或者其他类型的用户。

2\. 每个商用开发者只能申请一个普通测试账号和一个全托管服务测试账号。（各自最多只能申请一个账号，但可以同时申请普通测试账号和全托管服务测试账号）。

3\. 申请半托管权限的测试账号是基于普通测试账号进行申请，申请后是在原本的普通测试账号上新增半托管业务权限。

4\. 申请全托管服务测试账号不能在普通测试账号基础上升级，需另外注册一个全托管账号。

5\. 优先使用与商用开发者同主体同法人的卖家账号申请为普通测试账号和全托管服务测试账号。如若遇到同主体同法人的卖家账号下6个店铺名额已满，无法再申请测试账号的特殊情况，允许主体不同但同法人的企业申请普通测试账号和全托管服务测试账号。但必须在申请邮件中进行确认。

6\. 普通测试账号和全托管服务测试账号的开通有效期都是一年。账号过期后如需续签，需要重新按下文要求发申请邮件，然后再走一遍申请流程。申请审批通过后，新的账号有效期仍然是一年。请注意：账号过期有二种表现：

（1） 测试账号登陆后，显示账号暂时不可用，如下：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1695786074667__AijE.png)

（2） 测试账号登陆后，经营大类过期。表现为：测试店铺的商品类目无法选择。

  


##   


## 2、三类测试账号通用规则：

###   


### 2.1、测试账号使用规范

测试账号仅供测试使用，请遵守以下规范：

如因不当使用测试帐号，影响正常买卖家体验，或对平台造成其他恶劣影响，ISV公司需承担全部责任，包括但不仅限于因此所带来的平台资损。

在任何情况下，平台均会对该测试店铺下可能产生的交易纠纷判为商家全责，且不会进行任何可能的平台赔付。

###   


### 2.2、测试账号允许的操作

####   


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

##   


## 1、整体说明

半托管业务基于正常平台商家店铺（商家自运营店铺）进行升级，如您已有普通测试账号，则无需单独申请测试账号，仅申请 _半托管业务权限_ 即可；如您还没有普通测试账号，请先申请普通测试账号；

**【重要提示】**

1.目前只支持商用开发者申请半托管测试账号；

2.最多允许申请一家半托管店铺测试账号；

3.半托管业务基于平台商家店铺升级，当前除申请相关店铺/商品权限外，暂时不需要进行其他额外的申请；

4.**强烈建议使用chrome、firefox edge浏览器，如果用了其他浏览器出现问题，建议先切换以上浏览器试试；**

##   


##  2、申请权限

半托管业务当前仅开放资质申请、商品发布及发货相关服务，**使用****注册普通测试账号的绑定邮箱****发送申请邮件到AE开放平台技术支持邮箱（**[aeop-support@aliexpress.com](mailto:aeop-support@aliexpress.com)**），申请开通半托管业务权限；** 邮件标题为“【申请商用开发者普通测试账号开通半托管业务】- XXX”，其中XXX为应用名称。

邮件内容格式如下：

1.企业名称；

2.AE应用appkey：

3.应用名称；

4.速卖通开放平台的应用信息截图证明：

5.测试账号的店铺信息截图；

6.您需要开通半托管的商家ID；

7.您需要开通半托管的商品ID，如有附件请在此处标明“见邮件附件”，同时在附件中请标明商品ID列；【为避免命中管控类目，开通半托管的商品请不要选择带磁带电类目，不要特货类目，建议优先选择汽摩配或者鞋子类目】

**注意：** 我们将会核实您提供的appkey、企业和应用名称、发件人邮箱、商家ID、商品ID是否正确且有授权关系，如果出现如：发件人邮箱不是普通测试账号、发件人邮箱和商家ID不是对应关系、提供的商品ID不属于申请店铺等情况时，我们将无法正常处理您的申请邮件；

**关于邮件内容的注意事项：**

1、企业名称：请填写已经入驻过速卖通开放平台对应的企业名称。

2、AE应用appkey：已有appkey的填写对应的appkey。如果没有appkey的请先申请到对应的应用再进行申请：[应用申请流程](https://open.aliexpress.com/doc/doc.htm?nodeId=27493&docId=118729#/?docId=505)。

3、应用名称：请填写已经申请到的应用的名称（不清楚自己应用名称的，请前往应用管理页面进行查看）。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1695786210208__QxIY.png)

4、速卖通开放平台的应用信息截图证明：登录速卖通开放平台，进入应用控制台，提供类似如下的应用证明截图（证明该应用确实是ISV自家的应用）：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1695786218384__c2Ay.png)

5、测试账号的店铺信息截图：用测试账号登录到商家后台-账号设置中，截取下图，保留商家id和邮箱信息可见；

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1695786225735__VaUH.png)

6、需要开通半托管的商家ID：商家ID需要与发送申请邮件的邮箱是对应关系；

7、需要开通半托管的商品ID：商品ID需要与前面的商家ID为对应关系，在商家后台的商品管理模块可以获取商品ID。【为避免命中管控类目，开通半托管的商品请不要选择带磁带电类目，不要特货类目，建议优先选择汽摩配或者鞋子类目】

  


##   


## 3、开通权限

###   


### 3.1商家权限申请

收到邮件后，我们将在7个工作日内为您开通半托管升级入口，我们将邮件回复您，您收到回复邮件后，请登陆申请账号的对应商家工作台后台，查询以下功能：

  


菜单路径：商家工作台-店铺-半托管![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1695786688808__YhKH.png)

点击“我要开通”，签署半托管服务协议

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1695786697718__Tw3S.png)

  


请按照要求完成页面上的事项**。** 完成jit的考试和jit仓库绑定。

  


全部事项为“已完成”时，可点击下方“立即开通”按钮，查看到提示后即证明半托管商家权限申请完成

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1695786706662__JPgU.png)

### 3.2商品权限申请

  


我们会根据您在邮件中提供的商品ID开通商品权限申请入口。

在商家申请完成一个工作日之内，您可以在商品管理左上角查看到申请入口：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_4_1695786717356__sYMT.png)

  


点击进入后，您可以在新打开的列表中查看到您邮件中申请的商品已进入“可加入商品”Tab

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_5_1695786732174__QUcD.png)

  


点击操作列“加入”按钮，商品增加半托管授权，请维护好半托管物流、价格、库存信息。由于重量和尺寸是会影响实际的运费，**建议重量都填写 0.001。 尺寸都填写 0.01。 商品价格都填写0.01，之后再计算运费和零售价**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_6_1695786755810__f04T.png)

  


发布成功之后会在“已加入商品”列表展示，**就可以使用自己的测试买家账号下半托管的订单了。**

# 五、问题咨询渠道

##   


## 1、开放平台工单

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_7_1695786771167__Mqve.png)

##   


## 2、钉钉交流群

入群请备注“姓名+APPKEY+手机号” 。

“AE-开发者官方群-商用2群”群的钉钉群号： 70575005520

“AE-开发者官方群-商家自研群”群的钉钉群号： 118400005298
