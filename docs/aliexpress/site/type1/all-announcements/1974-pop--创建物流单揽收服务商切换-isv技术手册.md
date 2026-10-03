# POP- 创建物流单揽收服务商切换-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1974
- **Section**: All Announcements
- **docId**: 1974
- **Author**: WB01077531
- **Last modified**: 2025-09-16 17:42:03
- **Views**: 2533

---

POP- 创建物流单揽收服务商切换-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

为更好的服务POP商家上门揽收优化交仓时效，现在需要将江苏省、云南省地区的揽收服务商由圆通速递切换至申通速递服务，实现整个POP偏远地区揽收服务商能力统一，提升POP偏远地区入仓时效；

  


物流服务商切换公告：[Buy Products Online from China Wholesalers at Aliexpress.com](https://csp.aliexpress.com/m_apps/message/notice?spm=a2g3i.newworkbench.notice.8.255423f1pbx4X6&msgId=15789&lang=zh_CN&gmtCreate=1757387543107&categoryId=9999&subCategoryId=8888&channelId=2001)

# 2、时间节奏

2.1、项目范围：**POP跨境商家**

2.2、**项目切换时间：9/30日切换**

**2.3、涉及发货城市：江苏省、云南省**

**2.4、切换事项：地区揽收服务商由** 圆通速递-揽收**切换至****申通国际-揽收**

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1758015639375-07585668-32fd-4ae8-862c-f24ce7ed7698.png)

2.5、揽收仓信息：

圆通速递-揽收 - TRAN_STORE_30549499—现状

申通国际-揽收仓 - TRAN_STORE_30140861—切换后

# 3、系统未升级影响

**预计9/30日开始首批切换，倘若在此之前未将申通国际-揽收仓维护进去，将无法预约使用POP上门揽收服务；**

  


#  4、API及改动点

  


**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  根据交易单查询可用物流方案| aliexpress.logistics.service.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST)| 没有改动，需要注意一下warehouseName字段返回的值变更  
  
**2**|  根据交易订单获取线上发货物流服务列表| aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid&methodType=GET/POST)（不建议使用，推荐使用序号1接口）|   
  
3| 创建子交易单线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)| 没有改动，需要注意warehouse_carrier_service字段的传参，如果是本次变更的揽收仓，如果传入新的值  
4| 创建线上物流订单| aliexpress.logistics.createwarehouseorder| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST)（不建议使用，推荐使用序号3接口）|
