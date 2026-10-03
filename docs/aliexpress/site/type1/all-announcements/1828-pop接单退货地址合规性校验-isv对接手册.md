# POP接单退货地址合规性校验-ISV对接手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1828
- **Section**: All Announcements
- **docId**: 1828
- **Author**: WB01077531
- **Last modified**: 2025-07-23 13:58:58
- **Views**: 11042

---

POP接单退货地址合规性校验-ISV对接手册

---

## 中文原文

# 一、业务背景和价值

近期平台发现部分POP中国跨境直发的包裹因维护的中国大陆退件地址不规范：出现纯英文、数字等情况，当存在以上信息，平台将无法进行包裹的退件处理。

为了让商家尽快收到退件包裹，我们近期将上线退件地址校验功能。当商家创建物流订单时，需要提供符合要求的退件地址，否则系统会提醒商家修正退件地址，修正后才可正常创建物流订单。该功能将于2025年3月11号起逐步上线，4月10日部分商家已灰度。因此，需商家对照下方的退回地址填写规范，在【物流中心】->【地址管理】->【退件地址】中确认您的地址是否规范，若有问题，请及时根据规则进行修改。

同时，针对商家使用ISV发货的场景，需排查确认商家ISV传的退件地址ID是否正确，避免因退件地址入参不规范导致的商家创单失败的问题，具体规范如下。

平台公告：[https://csp.aliexpress.com/apps/message/detail/v1?spm=5261.26073472.0.0.2f6f4edfqZE0U4&msgId=14256&language=zh_CN&gmtCreate=1741055163142&categoryId=9999&subCategoryId=9999&channelId=2001](https://csp.aliexpress.com/apps/message/detail/v1?spm=5261.26073472.0.0.2f6f4edfqZE0U4&msgId=14256&language=zh_CN&gmtCreate=1741055163142&categoryId=9999&subCategoryId=9999&channelId=2001)

# 二、时间节奏

1、项目范围：POP跨境中国直发

2、卖家工作台上线时间：2025年4月10日部分灰测中

3、ISV不改造对商家的具体影响：

  1. **期望ISV伙伴5月30日前完成改造，****若****5月30日后商家****配置多个退回地址且不符合规范要求，ISV在发货接口传入【退货地址】未过滤会导致商家创单失败；**



4、其他注意事项

  1. **报错提醒** ：退件地址“详细地址”格式不符合规范（请传入发货地=中国，语言=中文的地址）
  2. 提醒商家按照正确规范配置退货地址，ISV按照上述规则传入正确的【退货地址】ID
  3. **特殊情况处理** ：如果商家在使用新功能过程中遇到问题，可以联系客服进行咨询和解决。



# 三、规范要求

**1、商家退件地址填写注意事项**

一、针对**香港发货的包裹，退件地址请填写香港地址** ，若您填写大陆地址将无法退回；

二、退件地址填写退则

字段| 规则要求  
---|---  
**详细地址**| **1、不支持纯英文字母、纯数字、纯特殊字符/空格，且必须包含至少一个中文字符****2、且不少于4个字符**  
**联系人姓名**| **1、不支持纯英文字母、纯数字、纯特殊字符/空格，且必须包含至少一个中文字符****2、且不少于2个字符**  
**联系电话**|  （1）通用规则：不能为空（2）特殊规则：当收货地址的国家=中国，且“省”字段**不为** _香港特别行政区_ /_澳门特别行政区_ /_台湾_ 时，需要满足 a、手机号第一位为1 b、第二位为3到9 c、第三到第十一位为任意数字  
  
  


**2、ISV对接要求**

通过ISV发货的商家，在商家按照如上规则配置退货地址后 ，ISV公司需按照以下规则传入退货地址ID

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1746761564429-d2017eb9-7d26-4bed-9eb8-cac0cfe1f770.png)

地址类型=**退货地址** 默认=**true** 地址所在国家=**China** 语言=**中文/本地语言**| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1746761552178-394c94a7-007c-417b-9adf-ea7bc5080dcc.png)  
---|---  
  
#   


#  四、API及改动点

  


确保ISV在发货接口传入【退货地址】的时候，如果有多个默认地址，过滤规则如下，避免出现英文导致创单失败

1、地址类型=退货地址

2、地址所在国家=China

3、语言=中文/本地语言

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  创建子交易单线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)| 新增上述校验  
  
#
