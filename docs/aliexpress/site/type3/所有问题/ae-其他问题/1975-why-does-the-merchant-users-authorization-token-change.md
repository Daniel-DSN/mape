# Why does the merchant user's authorization token change?

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1975
- **Section**: 所有问题 / AE-其他问题
- **docId**: 1975
- **Author**: 铂榕
- **Last modified**: 2026-02-09 17:14:12
- **Views**: 798

---

There are two scenarios in which the token may change: 1. The merchant actively clicks the authorization button on the service marketplace product page, which triggers a token change. 2. The merchant does not click authorization, but the token changes at the time when renewal takes effect. In this case, please contact the support representative to check whether the app has the "dynamic_token" extended attribute, as this attribute causes the token to change upon renewal.

---

## 中文原文

Token发生变更有两种情况：

1\. 商家在服务市场的服务使用页面主动点击了去使用按钮，此时会导致token发生改变；

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_aaa_1770628362549__nev6.png)

2\. 商家未点击授权，但是服务市场购买多笔订单，第一笔授权到期，第二笔订单自动生效时间点会发生token改变。
