# POP-德/波/意/英【扩展城市】必填-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2007
- **Section**: All Announcements
- **docId**: 2007
- **Author**: WB01077531
- **Last modified**: 2025-12-26 14:28:16
- **Views**: 3035

---

POP-德/波/意/英【扩展城市】必填-ISV技术手册

---

## 中文原文

# 一、业务背景和价值

为提升末端服务商配送效率，降低正向包裹派送失败和退回率，提升消费者收货体验和降低商家退款，特此针对部分收货国家增加"扩展城市"必填校验。

# 二、时间节奏

1、项目范围：

  1. 业务范围：POP
  2. 订单范围： ship to 德/波/意。



2、卖家工作台上线时间：已上线

3、API上线时间（ISV可以正式调用的时间）：2025年12月18日

4、正式生效时间：2026年1月25日。在正式生效前，允许ISV自由测试和完成改造，否则到期就报错或者功能阻断。

# 三、API及改动点

## **3.1、业务变化点：**

**Before（二层区划）**| **after（三层区划）**| **业务含义（如意大利）**  
---|---|---  
state| state| 大区  
city| city| 州  
  
| district（部分国家新增，如德/意/波/英）| 城市  
  
## **3.2、系统变化点**

**模块**| **页面**  
---|---  
**物流-我要发货-订单详情**| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730214573-a05b5638-79c6-49cb-9104-eb0d35572894.png)  
**线上发货-编辑页面**| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730254707-7c1abd61-1928-4f33-bdb3-6b450a724266.png)![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730297506-2b3451b7-1da2-4701-a0d7-75ddb2283c0b.png)  
**订单导出**| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730317721-cd27647d-b57d-4fc7-a9e3-7cd93b1b705b.png)  
  
  1. **API介绍**



**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 新版交易订单详情查询| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cfRWESb#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cfRWESb#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| receipt_address 内新增买家下单时填写的【扩展城市】 字段，字段名为"tAN"![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730336501-3a2cd16b-46e8-42ef-8fad-0c95ec88504d.png)  
2| 订单收货信息查询| aliexpress.trade.redefining.findorderreceiptinfo| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.redefining.findorderreceiptinfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.redefining.findorderreceiptinfo&methodType=GET/POST)| 返回结果中新增买家下单时填写的【扩展城市】 字段，字段名为"tAN"![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730352511-556c41af-325f-48bb-a675-266c26608c4d.png)  
3| 买家订单物流详情解密| aliexpress.trade.seller.order.decrypt| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.seller.order.decrypt&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.seller.order.decrypt&methodType=GET/POST)| 解密结果中新增买家下单时填写的【扩展城市】 字段，字段名为"tAN"![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730364508-5d9d4703-9b4b-40c6-b754-6ec3b596e1e8.png)  
4| 创建子交易单线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=retry_cancel_event&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?tb_eagleeyex_scm_project=retry_cancel_event&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST)| 1、针对交易订单返回"tAN"字段有值得订单，收件人“区”字段** _（_** _address_d_t_os/receiver/county_ _）_ 由 _选填_ 改为 _必填_ 校验（如交易订单该字段没有值，则不会强校验）上述校验针对明文地址场景，如使用oaid创建线上物流单，无影响2、报错文案：收件人地址的“区”为空，请补充完善"。![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766730408306-a8802cd0-3faa-40fd-96ae-e03fb994589d.png)
