# 全托管&半托管-JIT跨仓群合单-ISV改造文档 V2.0

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1616
- **Section**: All Announcements
- **docId**: 1616
- **Author**: WB855413
- **Last modified**: 2024-05-06 18:03:07
- **Views**: 6558

---

全托管&半托管-JIT跨仓群合单-ISV改造文档 V2.0

---

## 中文原文

# 一、业务背景及价值

#   


随着托管业务规模逐步扩大， 江浙沪家百家居类目与广东/福建的服饰为高需要合单的品类，由于这些类目多数为跨省备货，买家一笔订单会拆单发货。

为了提升托管服务买家体验并满足商家经营诉求，故平台推出跨仓群合单的上门揽服务，针对跨大区做JIT发货的商家，提供空运线路的上门揽服务；

但空运链路对商家的发货品有要求，如果物流服务商将商品揽收后，在空运干线的安检环节发现有不支持空运的商品；

为了保证订单能正常履约，这部分订单平台会先发起取消，再改仓生成新的采购单，发往就近的陆运可达仓进行履约。

因此针对该情况，在系统侧 平台会先发起 取消原仓库的采购单，再同步1:1创建新仓的采购单，且新采购单 不需要商家重新做确认和发货操作，会直接推进到已发货状态；

同时针对新老采购单，系统都会增加【改造入库】标记，并同步记录各自的关联PO单号，方便商家理解。

#   


#   


二、项目范围

  


半托管/全托管的JIT订单

#   


#   


三、API及ISV伙伴改动点

#   


注意：卖家工作台429已上线相关功能；由于不涉及新增API接口，只是在当前接口的扩展字段中新增补充信息的回传，ISV伙伴可自主评估如何在自己的产品中增加此信息的展示。

##   


## 变更点

## 查询接口如下

**序号**  
| **API名称**  
| **开放平台API路径**  
| **改动点**  
  
---|---|---|---  
1| 采购单分页查询  
| aliexpress.ascp.po.pageQuery| 历史API入参不变，当前的响应数据的extend_fields 字段中，增加扩展信息的回传  
2| 查询采购单号  
| aliexpress.ascp.po.query| 历史API入参不变，当前的响应数据的extend_fields 字段中，增加扩展信息的回传  
  
  


  


  


extFields 会新增的key以及其业务含义

  


Key  
| 业务含义  
  
---|---  
cancelRemark  
| 采购单取消原因  
  
isChangeStoreOrder  
| 是否命中了 改仓入库  
  
originPurchaseOrderNo  
| 原采购单号  
  
newPurchaseOrderNo  
| 新采购单号  
  
  
  


  


CSP商家后台展示示例

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1714989758574__58fN.png)

  


  


  


## 推送消息

  


现有主动推送给ISV的消息体，新增扩展字段extFields，扩展字段新增key同上，在以下推送中包含上面的key

  


**通过扩展字段实现，key同上**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

public class POUpdateEventDTO4Erp {

/**

* 事件编码 如：PO_CREATED,PO_SUPPLIER_APPROVED

* 具体参考 jit业务入库消息枚举

*/

private String eventCode;

/** 变更时间 格式 yyyy-MM-dd HH:mm:ss */

private String modifyTime;

/**

* 行业 AECHOICE代表全托管, AEFF代表半托管; 

* businessMode含义更明确,建议参考businessMode

*/

private String merchantCode;

/** 供应商ID */

private Long supplierId;

/**

* 业务类型

* 1代表全托管JIT,9代表半托管JIT,详见businessMode字段说明

*/

private Integer businessMode;

/** 采购单号 */

private String purchaseOrderCode;

  


/** 扩展字段 */

private Map<String, String> extFields;

}

#   


#   


四、历史相关公告链接

﻿

[https://open.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.5fa5ee0cRbLLM1#/announcement/detail?id=1588&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=qgz5d6](https://open.aliexpress.com/announcement/index.htm?spm=a2o9m.11193487.0.0.5fa5ee0cRbLLM1#/announcement/detail?id=1588&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=qgz5d6)
