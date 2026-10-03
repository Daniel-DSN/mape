# OAID-Address Transmission Specification for Creating Logistics Orders

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1411
- **Section**: All Announcements
- **docId**: 1411
- **Author**: 墨焰
- **Last modified**: 2024-01-25 19:45:56
- **Views**: 9780

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

亲爱的开发者： 

近期平台收到商家反馈，部分速卖通商家使用ERP发货后，存在收件人地址与原始下单地址不一致的情况，经平台排查，不一致原因为：

1、从速卖通平台调用地址接口的信息，在通过ERP创建物流单时，与菜鸟的物流单地址字段匹配错误；

2、ERP在创建物流单时对地址进行了处理（如对连接符-会自动转换成空格、自动去掉特殊字符、字段与字段之间默认增加空格等）

上述原因导致消费者交易订单下单的地址信息，与菜鸟接收到的派送地址信息不一致，影响了末端包裹派送和收件时效，导致消费者进线投诉，影响平台消费者体验。

为减少上述问题产生，提升消费者收货及合单体验，自2023年9月11日开始，通过OAID创建的物流单，菜鸟默认使用OAID对应的交易订单中所有地址信息作为履约地址，不再使用ERP传输的地址内容，所以请各位开发者们遵循如下规范：

①使用OAID创建物流单，创建完成后，切勿对OAID创建的物流单地址做任何字段的修改！

②如商家有修改地址诉求，则必需对该笔订单OAID解密后，使用明文情况下修改地址（国家、省份、城市也需解密后修改）。非解密状态下修改的国家、省份、城市 也将无法生效！

③已修改地址的订单，请勿向菜鸟接口传入OAID。如果传了OAID，修改的国家、省份、城市、姓名、电话、地址都不会生效。

  


如未按上述规范变更地址，可能产生菜鸟履约地址与商家修改地址不一致，导致消费者无法收到货物产生投诉及资损。感谢大家的支持~

  


首个试运行国家为以色列 ，待项目稳定后，逐步开放更多国家，届时会再次公告通知。

  


本公告适用开发者应用类型如下：AliExpress-企业ERP，AliExpress-物流管理，AliExpress-订单管理，AliExpress-商家自研系统。（调用API 为AE-物流 aliexpress.logistics.order.createorder）

  


如您有任何疑问可以在开放平台提交工单进行咨询，感谢您的理解和配合。
