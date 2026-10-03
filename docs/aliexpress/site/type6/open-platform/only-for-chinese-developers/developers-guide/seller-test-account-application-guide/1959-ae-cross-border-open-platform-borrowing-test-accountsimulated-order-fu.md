# AE Cross border Open Platform Borrowing Test Account&Simulated Order Function Manual

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1959
- **Section**: Open Platform / Only for Chinese developers / Developer's Guide / Seller Test Account Application Guide
- **docId**: 1959
- **Author**: WB01077531
- **Last modified**: 2025-09-10 11:14:37
- **Views**: 1735

---

AE Cross border Open Platform Borrowing Test Account&Simulated Order Function Manual

---

## 中文原文

### 一、产品概述

  1. 面向对象：AE跨境ISV（暂未支持自研ISV）
  2. 使用场景：
  3. 借用测试账号：当ISV需要买卖家测试账号体验AE平台功能或调试API时，可借用平台提供的测试账号功能快捷体验，无需采用个人邮箱/公司信息注册卖家店铺及买家账号，极大提升ISV对接平台效率。
  4. 模拟订单：当ISV开发订单管理功能需要模拟生成订单API调试履约功能时，可通过在平台借用的测试买卖家账号及卖家商品ID一键模拟下单，无需手动注册买家账号并跳转买家端下单，提升接口联调效率和便捷性。



### 二、功能模块说明

#### 2.1 借用测试账号

ISV登陆开发者控制台，通过【控制中心】-【管理】-【常用工具】-【借用测试账号】中申请借用平台测试账号，可查看筛选历史申请的账号记录及过期时间

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1756972571581-93514137-167c-4044-8158-85426a7fb579.png)

点击【启用】后选择需借用的业务模式账号并点击确认后后即可申领成功

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777476991-f0e86fb1-5da9-47c5-a52d-cf98260a970a.png)

申领成功后即可查看卖家id及买卖家邮箱，并支持点击买卖家Login按钮可快速登录到AE买家端后台/AE卖家端后台

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1756972831310-5bb15efd-615e-4b15-9e07-4a22f4824515.png)

平台规则：

  1. 借用的测试账号有效期30天，过期后将失效不能使用，您可重新申请领用
  2. 同一国家+同一账号模式下仅能申请一个有效账号，如已申请过账号且在有效期内则无法重复申领，可以申请其他国家/其他模式的账号



#### 2.2 ISV 获取授权token（区分授权方式）

2.2.1 **允许登陆用户授权** ：按照正常的商家授权链路，获得租用账号的 token，根据该 token 去做后续操作（包括但不限于商品、订单、物流相关的API接口调试）

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/95956505/1746780070684-f25a6a3d-09df-424a-a93e-581240e34b43.png)2.2.2 **允许订购者授权：** 在上面获取租用测试账号的 token 的基础上，需要首先使用申请的测试卖家账号登陆服务市场购买对应应用的服务。

服务市场链接：<https://marketplace.aliexpress.com/web/home.html>

#### 2.3 模拟订单

ISV在应用详情页【常用工具】-【测试订单】中模拟创建订单，可查看历史创建的订单信息

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1756974169576-ce335806-cc33-48d8-bb43-e563e09a485f.png)

点击【创建测试订单】后输入测试用例、选择借用有效期的卖家账号（如未申领过请先在【借用测试账号】中借用）、输入已选卖家店铺内的商品ID（要求填写该账号店铺下已上架且有库存的商品ID）及数量、收货地址及备注后完成订单创建，您可基于订单号调用测试交易API，订单状态默认为未支付。

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1756974229471-ef15c35a-9d3f-4cd8-8f9b-73e36c4c1400.png)

如需支付及发货请点击订单号跳转到AE买家后台订单页发起支付及其他操作

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1756974269189-63a0bf7e-097f-4a67-acb4-74d71f7164f3.png)

平台规则：

  1. 创建的订单状态为未支付，如超时未支付则订单状态会变为已关闭。



#### 2.4 常见FAQ

  1. 同时登录卖家账号和买家账号可能会有账号状态的冲突问题，建议打开1个正常模式标签页+1个无痕模式标签页使用。
