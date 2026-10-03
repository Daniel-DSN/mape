# AE CDN域名切换通知

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=8666
- **Section**: All Announcements
- **docId**: 8666
- **Author**: WB01077531
- **Last modified**: 2026-09-11 10:24:28
- **Views**: 4023

---

AE CDN域名切换通知

---

## 中文原文

# 一、背景

阿里云全面禁止使用alicdn.com域名, 证书也不再签发，FB2原先的 CDN 域名 ae01-ae05.alicdn.com 9.23（由于双节影响，由930调整为923）即将下线，需全量切换至新域名 ae-pic-a1.aliexpress-media.com。9.23后ae01-ae05.alicdn.com域名将不可访问。

下线域名：

ae01.alicdn.com

ae02.alicdn.com

ae03.alicdn.com

ae04.alicdn.com

ae05.alicdn.com

​  


举例：

以下域名的URL在9.23后将不可访问

[https://ae01.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae01.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae02.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae02.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae03.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae03.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae04.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae04.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae05.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae05.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

需要全部替换域名为ae-pic-a1.aliexpress-media.com，返回如下域名的URL

[https://ae-pic-a1.aliexpress-media.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae-pic-a1.aliexpress-media.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

# 二、范围

包括但不限于以下场景：

  1. 商品（商品主图、商品详描图等）
  2. 订单快照（商品图片等）
  3. 店铺相关（头像、背景图等）
  4. 营销相关（商家营销图等）
  5. ... (所有涉及图片URL的场景)



# 三、改造方案

### 方案一

数据量不大的，可以直接刷DB里的存量数据，replace ae01-ae05.alicdn.com 为 ae-pic-a1.aliexpress-media.com。

### 方案二

读取DB后，接口返回前，统一替换域名

参考代码
