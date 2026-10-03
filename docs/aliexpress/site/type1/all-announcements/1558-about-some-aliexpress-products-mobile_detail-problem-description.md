# About some AliExpress products  mobile_detail problem description

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1558
- **Section**: All Announcements
- **docId**: 1558
- **Author**: WB01077531
- **Last modified**: 2024-01-29 10:25:48
- **Views**: 5306

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

## 问题背景：

近期有收到关于速卖通商品以下反馈问题：商品在调用发品或编辑接口过后，实际mobile_detail有数据，并且移动端正常展示，但是在速卖通csp后台商品详情页面中看，mobile_detail数据没有正常展示，显示为空。

  


## 问题定位：

经定位，该问题是由于在发品或商品编辑接口调用中，web_detail并未使用平台要求详描格式数据。比如端详描为html数据情况下，直接传递了html格式的大String数据，

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

"web_detail": "ÇÃLIMPAFÁCIL<br>34LDECAPACIDADE<br>ÇÃDESCONGELAR<br>RECEITASPRÉ-PROGRAMADAS<br>ÇÃTRAVA-PAINEL<br><p><imgsrc=\"https://ae01.alicdn.com/kf/Sca8f49fb5c424fa18849e7a0a99bcda50.jpg\"/><imgsrc=\"https://ae01.alicdn.com/kf/S124a1a9b2ad94f8085830dfbea589ffaQ.jpg\"/><imgsrc=\"https://ae01 .alicdn.com/kf/S539f02cefc9c4796b403c42058b35af0n.jpg\"/><imgsrc=\"https://ae01.alicdn.com/kf/S90971d3fc6ea4166af270da7a4428505N.jpg\"/><imgsrc=\"https://ae01.alicdn.com/kf/S92a094cccfc74c5e905e2af6d6edb7671.jpg\"/><imgsrc=\"https://ae01.alicdn.com/kf/Sca8f49fb5c424fa18849e7a0a99bcda50.jpg\"/></p>"

并未使用平台要求如下格式数据。

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

"web_detail": "{\"version\":\"2.0.0\",\"moduleList\":[{\"type\":\"html\",\"html\":{\"content\":\"<h1><font color=\\\\\"#b9b6cc\\\\\">测试</font></h1>\"}}]}"

从而导致商品的mobile_detail数据在csp后台无法正常渲染展示，显示为空。

  


## 平台建议：

后续的商品发布及编辑操作。请严格按照平台要求的商品详描格式数据设置web_detail及mobile_detial后再调用接口，以避免该问题的继续出现（web_detail及mobile_detial都是需要严格按照平台要求的数据格式赋值的。如上示例，web_detail的非合规传值影响了mobile_detail的展示）。

针对该类问题的存量问题，可通过下面两种方法进行处理：

1、通过商品编辑接口，规范设置详描数据后调用。（目前暂不支持，年后发布优化后可使用。当前如需解决该问题，请使用方法2）

2、在商家csp后台手动重新设置mobile_detail后提交。

  


相关链接：[商品详描原数据格式说明](https://open.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3cc87dc9y0d4ID&nodeId=27493&docId=118729#/?docId=725)
