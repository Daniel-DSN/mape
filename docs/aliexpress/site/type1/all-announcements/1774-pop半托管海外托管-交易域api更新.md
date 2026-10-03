# POP&半托管&海外托管-交易域API更新

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1774
- **Section**: All Announcements
- **docId**: 1774
- **Author**: WB855413
- **Last modified**: 2025-01-24 10:53:46
- **Views**: 6674

---

POP&半托管&海外托管-交易域API更新

---

## 中文原文

# 一、业务背景

  


为了提升商家对账对账效率降低商家运营成本，交易域API在不断迭代更新，近期平台已发布部分API，期望ISV伙伴们尽快完成对接。

  


**项目范围：跨境与本地POP，半托管，海外托管**

  


**时间节奏：****12月16日已发布上线**

#   


#   


二、API及改动点

  


aliexpress.trade.new.redefining.findorderbyid 新版交易订单详情查询

  


金额字段| ISV对应字段  
---|---  
**产品总金额** total product amount| init_oder_amount  
**物流费用** logistics costs| logistics_amount   
**调价金额** order price adjustment amount| adjust_fee  
**预计增值税** price including VAT| include_tax_fee  
**店铺优惠** store discount amount| promotion_fee  
**订单金额** New seller perspective on order amount, consistent with merchant backend amount| new_seller_order_amount  
  
**预计可得**|  self_ship_estimated_revenue 半托管发货预计可得（self ship estimated revenue）  
semi_switch_ship_deadline自发货预计可得（semi_switch ship deadline）  
**买家视角订单金额** buyer order amount| actual_fee - 买家支付币种，没有计算支付手续费  
**买家支付金额** buyer payment amount| payment_amount - 对齐商家后台的买家实付  
**付款时间** payment success time (same meaning as the gmtPayTime field in the order list) (this time is US Pacific Time)| gmt_pay_success
