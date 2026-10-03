# POP-物流解决方案升级-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1979
- **Section**: All Announcements
- **docId**: 1979
- **Author**: WB01077531
- **Last modified**: 2026-05-25 14:36:30
- **Views**: 11922

---

POP-物流解决方案升级-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

为进一步提升快速类线路的平台物流体验，并给商家带来更多生意增量和权益保障，现平台对菜鸟无忧物流-优先 （AliExpress Premium Shipping）这条物流线路启动全面升级计划。

  1. 全面时效提速：商家配合独立组包，物流侧从揽收开始进行快速资源保障，全链路时效显著提速
  2. 服务保障升级：货值赔付上限提升至5000元，并实现POD全面有效的覆盖



基于以上背景期望ISV伙伴们能够积极进行相关开发工作，避免商家发货受阻~

# 2、时间节奏

  1. 项目范围：
  2. 商家：POP跨境
  3. 买家：13国（英国、德国、荷兰、意大利、波兰、阿曼、卡塔尔、巴林、以色列、大韩民国、日本、澳大利亚、新西兰）
  4. 二期新增国家：28国（智利、沙特阿拉伯、阿根廷、哥伦比亚、南非、秘鲁、阿拉伯联合酋长国、阿尔及利亚、科威特、越南、泰国、菲律宾、新加坡、柬埔寨、加拿大、墨西哥、西班牙、法国、比利时、挪威、葡萄牙、瑞典、捷克、爱尔兰、奥地利、塞尔维亚、保加利亚、丹麦）
  5. 二期上线时间：北京时间1月15日16：00
  6. 三期新增国家：16国（爱沙尼亚、冰岛、法属波利尼西亚、芬兰、克罗地亚、拉脱维亚、立陶宛、卢森堡、马耳他、瑞士、塞浦路斯、斯洛伐克共和国、斯洛文尼亚、希腊、匈牙利、留尼汪）
  7. **卖家工作台上线时间：10月17日上线（原10月15日上线延期）**
  8. API上线时间：10月17日（原10月15日延期）
  9. 涉及解决方案：CAINIAO_PREMIUM
  10. 变更事项：
  11. ①针对无忧优先的包裹需要商家**单独组包** 交付，以实现物流时效升级；
  12. ②针对无忧优先的包裹小包打tag【**快网组包** 】，以便商家快速查询筛选订单单独组包；
  13. ③针对无忧优先的包裹，商家单独组包交付后会进行单独物流保障和货值保障等升级服务；
  14. ④针对无忧优先的包裹商家无需额外订购货值保障升级服务，命中无忧优先解决方案=CAINIAO_PREMIUM，且目的国为13国的，isv端面需下线高货值投保入口（开放平台文档宣导），国家二字码："GB", "DE", "NL", "IT", "PL", "OM", "QA", "BH", "IL", "KR", "JP", "AU", "NZ"；二期新增28国，国家二字码："CL","SA","AR","CO","ZA","PE","AE","DZ","KW","VN","TH","PH","SG","KH","CA","MX","ES","FR","BE","NO","PT","SE","CZ","IE","AT","RS","BG","DK";三期新增16国，国家二字码："EE"、"IS"、"PF"、"FI"、"HR"、"LV"、"LT"、"LU"、"MT"、"CH"、"CY"、"SK"、"SI"、"GR"、"HU"、"RE"
  15. 系统未升级影响：
  16. 组包影响：如果不限制无忧优先单独组包会存在调用组包接口报错，如果ISV12月10日（原10月28日延期）未改造的，导致商家组包失败；
  17. 保险增值服务影响：如果ISV12月10日（原10月28日延期）未改造，商家无法选用货值保障，会产生商家客诉；



# **3、业务流程图**

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/svg/21756395/1759128600655-a146fc5f-d66e-4847-9970-e13d673955d5.svg)

  


#  4、API及改动点

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  组大包预约交货| cainiao.global.handover.commit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=21215&path=cainiao.global.handover.commit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=21215&path=cainiao.global.handover.commit&methodType=GET/POST)| 入参：无变化出参：无变化**仅新增校验逻辑！！！** 新增组大包校验，若小包列表无忧优先标记一致性校验未通过则 组大包接单失败，新增错误码/错误信息透出错误码：P-088-0000-00-15-500错误信息：无忧优先需单独组包无法与其他包裹组包发货，请您筛选明细后预约交货  
**2**|  查询物流订单信息（推荐）| aliexpress.logistics.querylogisticsorderdetail| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0ce272zM#/api?cid=20892&path=aliexpress.logistics.querylogisticsorderdetail&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0ce272zM#/api?cid=20892&path=aliexpress.logistics.querylogisticsorderdetail&methodType=GET/POST)| 入参：无变化出参：在result.result_list下面新增List<String> tags字段，跟fee_list属于同级字段本次新增的tag对应的String是PREMIUM返回示例："tags":[ "PREMIUM"]  
**3**|  提供给ISV通过该接口查询小包信息| cainiao.global.handover.parcel.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21215&path=cainiao.global.handover.parcel.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21215&path=cainiao.global.handover.parcel.query&methodType=GET/POST)| 入参：无变化出参：新增小包无忧优先标记（planSeparateOpLevel）标记位置：com.cainiao.global.pms.response.OpenParcelOrderQueryResponse#featureskey：planSeparateOpLevel  
4| 创建线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.6dc8ee0croN7GG#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)| 入参：无变化出参：新增校验，如果商家额外投保，会报错拦截错误信息：无忧优先升级后，商家无需额外订购货值保障升级服务
