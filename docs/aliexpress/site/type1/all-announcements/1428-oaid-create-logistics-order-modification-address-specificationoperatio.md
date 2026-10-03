# OAID Create Logistics Order Modification Address Specification——Operation Country Expansion Announcement

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1428
- **Section**: All Announcements
- **docId**: 1428
- **Author**: WB855413
- **Last modified**: 2023-09-27 15:05:18
- **Views**: 7009

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

亲爱的开发者：

基于9月11日开放以色列关于OAID创建物流单后修改地址规范以来，通过数据观测，运营效果较好，故计划于10月9日继续开放除西班牙、法国、意大利、美国、以色列外的其他所有国家。

  


OAID的地址修改规范如下：

①使用OAID创建物流单，创建完成后，切勿对OAID创建的物流单地址做任何字段的修改！

②如商家有修改地址诉求，则必需对该笔订单OAID解密后，使用明文情况下修改地址（国家、省份、城市也需解密后修改）。非解密状态下修改的国家、省份、城市 也将无法生效！

③已修改地址的订单，请勿向菜鸟接口传入OAID。如果传了OAID，修改的国家、省份、城市、姓名、电话、地址都不会生效。

  


如未按上述规范变更地址，可能产生菜鸟履约地址与商家修改地址不一致，导致消费者无法收到货物产生投诉及资损。感谢大家的支持~

  


本公告适用开发者应用类型如下：AliExpress-企业ERP，AliExpress-物流管理，AliExpress-订单管理，AliExpress-商家自研系统。（调用API 为AE-物流 aliexpress.logistics.order.createorder）

  


如您有任何疑问可以在开放平台提交工单进行咨询，感谢您的理解和配合。

附：0911发布试运行公告链接：[https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1411&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=w6rf4t](https://open.aliexpress.com/announcement/index.htm#/announcement/detail?id=1411&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=w6rf4t)
