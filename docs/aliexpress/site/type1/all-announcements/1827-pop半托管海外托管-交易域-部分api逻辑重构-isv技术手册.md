# POP&半托管&海外托管-交易域-部分API逻辑重构-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1827
- **Section**: All Announcements
- **docId**: 1827
- **Author**: WB01355117
- **Last modified**: 2025-06-26 18:34:47
- **Views**: 8951

---

POP&半托管&海外托管-交易域-部分API逻辑重构-ISV技术手册

---

## 中文原文

# 一、业务背景和价值

为了提升ISV伙伴对接效率同时降低大量无效调用，开放平台计划将交易域API进行逻辑重构，重构后ISV伙伴可以在原本多API调用的情况下变为单API调用，大大提升开发和使用效率。

# 二、时间节奏

1、订单范围：POP，半托管，海外托管

2、API上线时间：2025.04.15 

3、ISV不改造对商家的具体影响：商家订单备注查不到

4、**2025.05.30 00:00:00 前支持切回旧版,****5月30日后续旧 API 下线**

#  三、API及改动点

商家订单备注查询接口下线

**计划下线 API**| **可替换的新API**| **改动点**  
---|---|---  
aliexpress.merchant.redefining.queryremark| aliexpress.trade.new.redefining.findorderbyid| 返回值的 `extend_map` 会额外返回 `remark` 字段, 值是商家订单备注![](https://cdn.nlark.com/yuque/0/2025/png/712082/1744618726872-bcccddae-5594-4f1b-a591-8ba9955408bd.png)  
aliexpress.merchant.redefining.queryremarks| aliexpress.trade.seller.orderlist.get| 返回值的 `extend_map` 会额外返回 `remark` 字段, 值是商家订单备注![](https://cdn.nlark.com/yuque/0/2025/png/712082/1744705109662-b9944ecc-7186-40f8-9f2c-46059fc39f62.png)
