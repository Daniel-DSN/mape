# 【Miravia跨境】海关描述接口的调整

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1999
- **Section**: All Announcements
- **docId**: 1999
- **Author**: WB01077531
- **Last modified**: 2025-12-16 11:17:33
- **Views**: 2379

---

【Miravia跨境】海关描述接口的调整

---

## 中文原文

各位ISV伙伴：

为了持续优化平台的服务结构与资源利用效率，并确保为您提供更加优质、稳定的服务体验，我们决定对海关描述相关的API进行一些调整。基于此，特此通知各位有关本次API调整的相关事宜，请仔细阅读并做好相应准备。 

### 一、调整详情：

1、[global.hscode.keywords.query](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cnyzAXj#/api?cid=21388&path=global.hscode.keywords.query&methodType=GET/POST) 通过关键字搜索海关描述hscode 

此接口将于2025年12月11日下线

2、[global.hscode.forecast.query](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0cnyzAXj#/api?cid=21388&path=global.hscode.forecast.query&methodType=GET/POST) 统一与渠道类目HScode预测接口

此接口针对校验逻辑进行了优化，接口输入输出字段无调整。平台会根据传入的csp商家账号，校验其是否关联了“非disable状态下的Miravia商家账号(即正常营业状态)”，若无关联，则返回调用失败，透出失败原因为账号权限未通过校验。 

### 二、问题咨询

关于此次openApi接入，各位ISV伙伴遇到任何问题，可以在开放平台提交工单进行咨询，问题分类选择"Miravia跨境"。

开放平台：https://open.aliexpress.com/?spm=a2o9m.11193531.0.0.559a4bd6Aufdyp

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765855037579-1fdc18e3-376f-45e1-b7ab-45f186321f39.png)
