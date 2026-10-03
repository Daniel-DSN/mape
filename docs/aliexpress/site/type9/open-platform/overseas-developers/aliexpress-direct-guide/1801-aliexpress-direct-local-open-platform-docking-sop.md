# AliExpress Direct Local Open Platform Docking SOP

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1801
- **Section**: Open Platform / Overseas Developers / AliExpress Direct Guide
- **docId**: 1801
- **Author**: WB01077531
- **Last modified**: 2025-04-03 15:33:05
- **Views**: 2461

---

Note that the following content only applies to local overseas ISVs (the main body of the company in the open platform is a local overseas body, ERP and merchant self-developed systems can be docked to the relevant APIs), does not apply to cross-border ISVs

  


## 1\. Link：

<https://openservice.aliexpress.com/?spm=a2o9m.11193535.0.0.f58259b2pYQ2rH>

  


## 2\. Registration rules：

[https://openservice.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.1919ee0csppqWf#/announcement/detail?id=1341&entitle=announcement&queryid=256&cntitle=announcement&_k=moqav9](https://openservice.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.1919ee0csppqWf#/announcement/detail?id=1341&entitle=announcement&queryid=256&cntitle=announcement&_k=moqav9)

  


## 3\. Process Guidelines - Developer's Guide：

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193495.0.0.21c46ec6H6YOHe&nodeId=27493&docId=118729#/?docId=1358](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193495.0.0.21c46ec6H6YOHe&nodeId=27493&docId=118729#/?docId=1358)

  


## 4.对接文档 api introduction

api module| api introduction| api reference  
---|---|---  
  
logistic| [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1803](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1803)| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1741946425302-2c00dbbb-cbbd-42f0-bb2d-f132636c22a4.png)  
  
transaction| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cJTDFTF#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cJTDFTF#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)|  _get order detail information---_ aliexpress.trade.new.redefining.findorderbyid _get order list information---_ aliexpress.trade.seller.orderlist.get  
aliexpress.solution.order.receiptinfo.getaliexpress.solution.order.fulfillaliexpress.trade.redefining.confirmshippingmode  
  
  
product | [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1806](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1806)| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1741946402628-edc3f717-963a-48e5-ae76-49f723172e18.png)

---

## 中文原文

Note that the following content only applies to local overseas ISVs (the main body of the company in the open platform is a local overseas body, ERP and merchant self-developed systems can be docked to the relevant APIs), does not apply to cross-border ISVs

  


## 1\. Link：

<https://openservice.aliexpress.com/?spm=a2o9m.11193535.0.0.f58259b2pYQ2rH>

  


## 2\. Registration rules：

[https://openservice.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.1919ee0csppqWf#/announcement/detail?id=1341&entitle=announcement&queryid=256&cntitle=announcement&_k=moqav9](https://openservice.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.1919ee0csppqWf#/announcement/detail?id=1341&entitle=announcement&queryid=256&cntitle=announcement&_k=moqav9)

  


## 3\. Process Guidelines - Developer's Guide：

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193495.0.0.21c46ec6H6YOHe&nodeId=27493&docId=118729#/?docId=1358](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193495.0.0.21c46ec6H6YOHe&nodeId=27493&docId=118729#/?docId=1358)

  


## 4.对接文档 api introduction

api module| api introduction| api reference  
---|---|---  
  
logistic| [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1803](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1803)| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0czMZ5Qv#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1741946425302-2c00dbbb-cbbd-42f0-bb2d-f132636c22a4.png)  
  
transaction| [https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cJTDFTF#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cJTDFTF#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)|  _get order detail information---_ aliexpress.trade.new.redefining.findorderbyid _get order list information---_ aliexpress.trade.seller.orderlist.get  
aliexpress.solution.order.receiptinfo.getaliexpress.solution.order.fulfillaliexpress.trade.redefining.confirmshippingmode  
  
  
product| [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1806](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.382e59b2fB8ywJ&nodeId=27493&docId=118729#/?docId=1806)| ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1741946402628-edc3f717-963a-48e5-ae76-49f723172e18.png)
