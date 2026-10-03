# 【重要】Miravia物流打包新接口上线通知

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1284
- **Section**: All Announcements / Important Notice
- **docId**: 1284
- **Author**: 赵耀
- **Last modified**: 2023-05-09 16:55:43
- **Views**: 2469

---

各位亲爱的开发者，以下内容为Miravia物流打包新接口技术操作文档，新接口于4月20日发布上线开放平台。

  


### **背景**

原Miravia物流打包接口仅透出接口请求结果，未透出打包结果以及对应描述，导致信息缺失和理解成本增加。

  


### 方案

1、考虑到改动原接口可能会存在风险，直接开发新物流打包接口，允许开发者们灵活切换接口。

2、新接口新增打包结果字段、打包失败描述字段，接口文档详情如下所示。

3、请各位开发者尽快切换接口，后续优化与维护仅针对新接口，完成全量切换后会下线老接口。

  


### 接口文档

  * **原接口名字：** Miravia物流打包
  * **原接口文档：**[https://open.aliexpress.com/doc/api.htm#/api?cid=21395&path=arise.logistics.pack&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21395&path=arise.logistics.pack&methodType=POST)



  


  * **新接口名字：** Miravia物流打包V2
  * **新接口文档：**[https://open.aliexpress.com/doc/api.htm#/api?cid=21395&path=arise.logistics.packing&methodType=POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21395&path=arise.logistics.packing&methodType=POST)



  


### 提示！！

  * 请各位开发者们切换新接口时进行打包测试！！打包失败场景可参考新接口文档打包失败原因字段描述！！
  * 若有问题，请登录开放平台点击【工单与处罚】<https://open.aliexpress.com/> ，提交工单问题分类选择【其他开放平台问题】，并在工单标题也备注【Miravia】，补充对应问题详情，将有技术团队响应对接



![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/82056439/1681290545638-333c35dd-dbba-4e81-8e33-d4a18b48ab5a.png)

![](https://intranetproxy.alipay.com/skylark/lark/0/2023/png/82056439/1681290552771-d711f1dc-6a72-4a29-b510-04e6c13b9628.png)
