# AER订单填IMEI码项目-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=10772
- **Section**: All Announcements
- **docId**: 10772
- **Author**: WB01077531
- **Last modified**: 2026-09-24 16:11:27
- **Views**: 1250

---

AER订单填IMEI码项目-ISV技术手册

---

## 中文原文

# **业务背景和价值**

俄罗斯国家 对IMEI 强制管控升级，**后续海关要求跨境包裹入境申报时，IMEI码必须申报** ，否则不允许入境。

  * **俄罗斯法案：** 俄罗斯计划设立统一的国家IMEI数据库，SIM卡关联手机IMEI码。登记每部手机的 _IMEI_ ，没有此注册，设备将无法连接到该国的网络，**手机无法联网使用** 。（2026.2 法案第一阶段批准通过）


  1. **根据俄罗斯通信部的公开声明，** 进口设备的IMEI码必须在**清关阶段提交至IMEI** 完成在国家IMEI数据库注册；大型零售商应主动将IMEI码提交至注册机构。
  2. **对跨境电商的影响** ：**IMEI码必须随货一起运输（而非在包裹妥投后从C 端获取），这要求在卖家/发货环节采集IMEI码。**


  * **IMEI码（** International Mobile Equipment Identity**）** 手机序列号：所有包含 SIM 卡的设备，均有IMEI码，例如手机等（每个 SIM 卡槽一个 IMEI；双 SIM 卡有 IMEI1 和 IMEI2）。IMEI码（国际移动设备识别码）由全球移动通信系统协会（GSMA）统一分配，作为移动设备的唯一身份标识。
  * 


# **项目范围**

  * 国家范围：AER
  * 租户范围：全托管，半托管
  * 涉及业务：POP、JIT（备注：仓发由仓库扫描实际填写）



当前仅售卖俄罗斯的品会存在此改动

# **时间节奏**

  1. ISV灰测逻辑：1013商家后台开始灰度，剔除使用ISV商家。1119项目全量，1013-1119期间若ISV侧有联调需求，提供商家ID至@赵耀(Froggen 赵耀)进行灰度名单添加。
  2. API上线时间：详见下面API接口部分说明
  3. ISV不改造对商家的具体影响：若不改造，则会导致需填写IMEI品的商家，订单无法发货



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

**POP：**

**​**  


**JIT：**

##  3.2API介绍

**序号**| **业务模式**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---|---  
**1**|  POP| 发货订单应发信息查询(跨境)| aliexpress.asf.seller.cb.fulfillment.info.get| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu&_mtopPrev_=sgvpc-pre-acs&tb_eagleeyex_scm_project=agent&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu&_mtopPrev_=sgvpc-pre-acs&tb_eagleeyex_scm_project=agent&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.asf.seller.cb.fulfillment.info.get&methodType=GET/POST)| 历史api：

  1. 传入参数：交易订单号
  2. 响应参数：新增返回 子单维度的是否需要填写IMEI码

新增返回值子单列表字段，与trade_order_id字段同级item_list新能力发布时间：1013发布  
**2**|  POP| 创建子交易单线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu&_mtopPrev_=sgvpc-pre-acs&tb_eagleeyex_scm_project=agent&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu&_mtopPrev_=sgvpc-pre-acs&tb_eagleeyex_scm_project=agent&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)| 历史api：

  1. 传入参数：declare_product_d_t_os 增加IMEI码字段

declare_product_d_t_os下新增imei_list字段，里面填对应商品数量的imei码imei_list:["xxxx","xxxx"]新能力发布时间：1013发布  
**3**|  JIT| 填写IMEI码| aliexpress.ascp.po.update.imei.codes| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.update.imei.codes&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.update.imei.codes&methodType=GET/POST)| 新增，用于填写货品IMEI码新能力发布时间：0923发布  
**4**|  JIT| AliExpress采购单查询API| aliexpress.ascp.po.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.query&methodType=GET/POST)| 历史api:

  1. extendFields新增imeiRequired=true代表该单据需要填写imei码
  2. 新能力发布时间：0923发布

  
**5**|  JIT| AliExpress采购单明细查询API| aliexpress.ascp.po.item.query| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.item.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.item.query&methodType=GET/POST)| 历史api:

  1. extendFields新增imeiRequired=true代表该货品需要填写imei码
  2. 新能力发布时间：0923发布

  
**6**|  JIT| 采购单分页查询| aliexpress.ascp.po.pageQuery| [https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.pageQuery&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=21022&path=aliexpress.ascp.po.pageQuery&methodType=GET/POST)| 历史api:

  1. extendFields新增imeiRequired=true代表该单据需要填写imei码
  2. 新能力发布时间：0923发布
