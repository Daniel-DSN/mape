# POP店铺-沙特增加National address-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2000
- **Section**: All Announcements
- **docId**: 2000
- **Author**: WB01077531
- **Last modified**: 2025-12-12 10:09:30
- **Views**: 2642

---

POP店铺-沙特增加National address-ISV技术手册

---

## 中文原文

# 1、业务背景和价值

据沙特政府2025年4月颁布的最新物流规范，自2026年1月1日起，所有包裹必须包含经认证的国家地址编码（National Address）方可进行运输。物流服务商将依法拒收不符合该标准的货件，未合规运输行为可能面临政府监管部门的行政处罚。

系统优化目标：

通过实施新型地址标准化解决方案，我们已完成物流分拣系统的智能化升级。该技术升级将有效提升地址识别准确率，优化末端派送效率，预计可实现：

  1. 分拣系统容错率显著降低
  2. 首次派送成功率系统性提升
  3. 全链路运营质量持续优化



# 2、时间节奏

2.1、项目范围：所有使用POP商家及其使用的ERP系统

2.2、卖家工作台上线时间：12/9 日

2.３、API上线时间（ISV可以正式调用的时间）：12/9 日

2.４、ISV不改造对商家的具体影响：如有请补充（必填类），如没有可忽略（非必填类）

  1. 4PL订单影响（12月9日起生效）
  2. 商家无法修改12月９日后下单的4PL订单中的「National address」**错误地址需通过物流服务商线下处理。４PL订单在平台侧有兜底逻辑，未含有／错误的短地址不会阻碍下单，仅可能影响未来物流承运商的末派。**
  3. 3PL订单影响（即时生效）
  4. **商家无法将完整的「National address」直接透传给第三方物流服务商，未透传会导致物流面单信息缺失或造成罚款。**



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765505204960-190af40d-1a88-4069-ace7-3767bb840b36.png)

  


## 3.2API介绍

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 创建子交易单线上物流订单| aliexpress.logistics.order.createorder| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=d11_stress_testing&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=d11_stress_testing&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)| 新增收件人地址入参natAddr字段，在address_d_t_os.receiver下面，跟city同级![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765505252358-e1ec20c4-6161-404e-860e-1adaa0392f5d.png)  
  
2| 新版交易订单详情查询  
| aliexpress.trade.new.redefining.findorderbyid| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| 返回的地址信息中新增nat_addr字段隐私加密规则：保留前2个和后2个字符，中间字符隐藏 例：TEST1234 -> TE****34![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765505290657-bc256d9d-df95-4845-937a-bc409774441e.png)  
  
3| 订单收货信息查询  
| aliexpress.trade.redefining.findorderreceiptinfo| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findorderreceiptinfo&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.redefining.findorderreceiptinfo&methodType=GET/POST)| 返回的地址信息中新增nat_addr字段隐私加密规则：保留前2个和后2个字符，中间字符隐藏 例：TEST1234 -> TE****34![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765505326668-a4e6afbe-ea9d-4ada-a8d3-3d115ffe154c.png)  
  
4| 买家订单物流详情解密| aliexpress.trade.seller.order.decrypt| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.seller.order.decrypt&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193494.0.0.4a4560951IYFT8#/api?cid=20905&path=aliexpress.trade.seller.order.decrypt&methodType=GET/POST)| 解密返回的地址信息中新增natAddr字段![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1765505356669-6fef1519-9649-4e06-812a-dd624eb14e5f.png)
