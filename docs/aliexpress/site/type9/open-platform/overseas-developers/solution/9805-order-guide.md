# Order Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9805
- **Section**: Open Platform / Overseas Developers / Solution
- **docId**: 9805
- **Author**: 万历
- **Last modified**: 2026-09-17 17:33:35
- **Views**: 17066

---

## Overview

This solution describes how Partners integrate with the AliExpress Order & Transaction APIs to query and monitor trade orders end-to-end. It covers the full order lifecycle, from order creation and payment, through risk control, shipping, buyer receipt confirmation, to order completion or closure. The integration sits between the Partner's ERP/OMS system and AliExpress trade data: Partners first pull order lists by time window or status, then retrieve order details to drive downstream fulfillment, after-sales handling, and order-completion judgment.

> **Core APIs involved:** `aliexpress.trade.seller.orderlist.get`, `aliexpress.trade.new.redefining.findorderbyid`

## Scope of Application

Dimension| Scope  
---|---  
Account Type| Seller-side Partners authorized to access trade order data  
Country/Region| Markets supported by AliExpress trade orders (subject to actual API documentation)  
Business Model| Standard trade order query and status monitoring (including COD order-closing scenarios)  
Item Type| Regular trade orders, including partial delivery orders  
Not Applicable| Scenarios outside order query, such as payment initiation or logistics fulfillment execution  
  
## Prerequisites

No.| Prerequisite| Verification Method  
---|---|---  
1| Partner has obtained API authorization for the Order & Transaction category| Call `aliexpress.trade.seller.orderlist.get` with a valid authorization and confirm a successful response  
2| Partner has a valid seller context bound to the authorized account| Confirm the order list returns data for the expected seller scope  
3| Partner system supports parsing JSON string fields (e.g. `extend_map`)| Parse a sample `extend_map` from `aliexpress.trade.new.redefining.findorderbyid` and extract `endReason`  
  
## Business Flow

### Business Flow Overview

  


## API Call Chain Orchestration

> ⭐ This module is the core orchestration of the solution: Partners first pull the order list, then query order details one by one, and finally judge the order outcome based on `order_status` and `endReason`.

### Main Flow Call Chain  


  


  * **Step 1** : [aliexpress.trade.seller.orderlist.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST) — Partner queries the order list by time window / status filter; the key output is the set of order IDs and their `order_status`.


  * **Step 2** : [aliexpress.trade.new.redefining.findorderbyid](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST) — For each order ID obtained in Step 1, Partner queries the order detail; the key output is `order_status`, `child_order_list`, and the `extend_map` field used to parse `endReason`.


  * **Step 3** : Status evaluation — Partner branches on `order_status`: statuses 1–5 are monitored; statuses 6–8 drive fulfillment and delivery tracking; status 9 requires parsing `endReason`; status 10 requires cancellation handling.



  


## Business Rules

### Core Business Rules

Rule Item| Rule Description| Consequence of Violation  
---|---|---  
Completion judgment| To determine whether an order completed normally, do not rely on `order_status=FINISH` alone; check the specific `endReason` code| Misjudging closed orders as completed orders  
endReason source| `endReason` is obtained from the `extend_map` of the child order (`child_order_list` dimension) returned by `aliexpress.trade.new.redefining.findorderbyid`; `extend_map` is a JSON string and must be parsed| Failure to extract the closing reason  
endReason timing| `endReason` can be parsed only when `order_status=FINISH`| Parsing returns empty or invalid values  
Payment processing| During `PAYMENT_PROCESSING`, if payment ultimately fails the order returns to the waiting-for-payment step; if it succeeds it advances to the risk control flow| Incorrect state assumption during promotion events  
Status monitoring| Statuses 1–5 (payment and risk control stages) require polling until the order advances| Missing orders that become ready for shipment  
  
### Key Enumeration Values Business Rules Table

Enum Value| Meaning| Business Handling Difference| Affects Branch (link back to API Call Chain Orchestration)  
---|---|---|---  
PLACE_ORDER_SUCCESS (1)| Order created, waiting for payment| Monitor only| Yes — API Call Chain Orchestration  
PAYMENT_PROCESSING (2)| Payment being processed by the payment institution| Monitor; may return to waiting-for-payment on failure| Yes — API Call Chain Orchestration  
WAIT_SELLER_EXAMINE_MONEY (3)| Waiting for seller to confirm amount (offline payment)| Seller confirmation required| Yes — API Call Chain Orchestration  
RISK_CONTROL (4) / RISK_CONTROL_HOLD (5)| Paid, under risk control| Monitor until passed or closed| Yes — API Call Chain Orchestration  
WAIT_SELLER_SEND_GOODS (6)| Paid, risk control passed, awaiting shipment| Trigger fulfillment| Yes — API Call Chain Orchestration  
SELLER_PART_SEND_GOODS (7)| Partial delivery| Continue shipping remaining items| Yes — API Call Chain Orchestration  
WAIT_BUYER_ACCEPT_GOODS (8)| All shipped, awaiting buyer receipt| Track delivery confirmation| Yes — API Call Chain Orchestration  
FINISH (9)| Order completed or closed| Parse `endReason` to distinguish normal completion from closure| Yes — API Call Chain Orchestration  
IN_CANCEL (10)| Cancellation pending seller confirmation| Handle cancellation confirmation| Yes — API Call Chain Orchestration  
  
### Key endReason Enumeration Groups

Group| Representative endReason Codes| Meaning  
---|---|---  
Normal completion| `buyer_accept_goods`, `buyer_accept_goods_timeout`| Buyer signed for receipt, or auto-confirmation after timeout  
COD order closing| `cod_pre_payment_failure`, `cco_audit_timeout`, `cco_audit_rejection`, `cco_audit_buyer_unreachable`, `fulfillment_cod_batch_exception`, `fulfillment_short_ship_cco_confirmed`, `fulfillment_short_ship_buyer_unreachable`, `fulfillment_shipped_close_ipay_acquire_failed`, `fulfillment_shipped_close_buyer_refuse`| COD-specific prepayment failure, CCO audit, and fulfillment exception scenarios  
Buyer-initiated closing| `buyerCannotPayment`, `buyerChangeCoupon`, `buyerChangeLogistic`, `buyerChangeMailAddress`, `buyerDonotwantOrder`, `buyerWantChangeProduct`, `otherReasons`, `sellerRiseOrderAmount`, `sellerDidnotuseBuyerLogisticType`, `buyerCannotContactSeller`, `productNotEnough`, `freightCommitDayNotMatch`| Buyer cancels before/after payment for various reasons (associated with the `buyer_cancel_notpay_order_reminder` scenario code)  
System automatic closing (transaction)| `buyer_pay_timeout`, `seller_check_pay_timeout`, `seller_reject_pay_amount`, `seller_send_goods_timeout`, `partial_shipping_overtime_closed`| Payment timeout, payment verification timeout/rejection, shipment timeout, partial delivery timeout  
System automatic closing (reverse transaction)| `chargeback_buyer_win_system_closed`, `in-sale-return-close-order`| Chargeback won before shipment; in-sale dispute closure  
CRO risk closing| `risk_reject_closed`, `security_close`, `security_close0`–`security_close9`, `AER_security_close`| Risk control rejection, iPay transaction risk, promotion closing, malicious action, sanction, seller risk, Korea name consistency check, post-shipment risk control, price subsidy risk control, fake shipment customs declaration  
CCO closing| `bops_manual_cancel`, `cco_bops_manual_close`, `cco_chatting_window_close`| Customer service manual handling, BOPs handling, robot interface closing  
Other reasons| `otherreason`, `buyer_cancel_notpay_order`, `buyer_cancel_group_after_pay`, `buyer_cancel_presell_after_pay`, `seller_account_closed`, `recharge_failed_close`, `cancel_order_close_trade`, `manual_check_pay_failure`, and other listed codes| Various buyer/seller/system scenarios, including account closure, recharge failure, group buy cancellation, etc.  
  
## Special Scenarios and Exception Handling

### Parsing endReason from extend_map

  * **Scenario description:** The order has reached FINISH and the Partner needs to determine whether it completed normally or was closed.


  * **Handling points:**


  * Query order detail via `aliexpress.trade.new.redefining.findorderbyid`


  * Locate the child order (`child_order_list` dimension) and read its `extend_map` field


  * Parse `extend_map` as a JSON string and extract the `endReason` value


  * Only parse when `order_status=FINISH`



Example: extend_map containing endReason

### Distinguishing Normal Completion from Closure

  * **Scenario description:** Multiple closing reasons exist, so completion judgment must be explicit.


  * **Handling points:**


  * Treat `endReason=buyer_accept_goods` or `buyer_accept_goods_timeout` as normal completion


  * Treat all other `endReason` codes as order closure and map them to the corresponding scenario group (COD, buyer-initiated, system automatic, risk, CCO, other)



### COD Order Closing

  * **Scenario description:** COD orders may be closed due to prepayment failure, CCO audit results, or fulfillment exceptions.


  * **Handling points:**


  * Match `endReason` against COD closing codes such as `cod_pre_payment_failure`, `cco_audit_timeout`, `cco_audit_rejection`, `cco_audit_buyer_unreachable`, `fulfillment_cod_batch_exception`, `fulfillment_short_ship_cco_confirmed`, `fulfillment_short_ship_buyer_unreachable`, `fulfillment_shipped_close_ipay_acquire_failed`, `fulfillment_shipped_close_buyer_refuse`


  * Route each code to the corresponding operational workflow (audit follow-up, fulfillment exception handling, buyer contact retry)



### Orders Pending Cancellation (IN_CANCEL)

  * **Scenario description:** The buyer has requested cancellation and the order awaits seller confirmation.


  * **Handling points:**


  * Detect `order_status=IN_CANCEL` from the order list or detail


  * Surface the order for seller decision and re-query after confirmation to obtain the final status and `endReason`



## Related API Index

API Name| Request Method| Brief Purpose  
---|---|---  
[aliexpress.trade.seller.orderlist.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)| GET/POST| **Get order list information** (entry point for order synchronization)  
[aliexpress.trade.new.redefining.findorderbyid](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| GET/POST| **Get order detail information** (status, child orders, extend_map)  
  
## Testing Flow

Step| Test Action| Verification Method  
---|---|---  
1| Call `aliexpress.trade.seller.orderlist.get` with a valid time window| Confirm the response returns order IDs and `order_status`  
2| Call `aliexpress.trade.new.redefining.findorderbyid` with an order ID from Step 1| Confirm the response returns order detail fields  
3| Find or simulate an order with `order_status=FINISH`| Confirm `extend_map` is present on child orders  
4| Parse `extend_map` as a JSON string| Confirm `endReason` is extracted correctly  
5| Verify branch handling for each status group (1–5, 6–7, 8, 9, 10)| Confirm the Partner system routes orders to the correct workflow  
  
> **Note:** Test orders covering all `endReason` groups (COD, buyer-initiated, risk, CCO, system automatic) may not be available in a single test environment; please supplement coverage according to the actual API documentation and available test data.

## FAQ

**Q: Why can't I get endReason for my order?**

A: `endReason` is only available when `order_status=FINISH`. It is stored in the child order's `extend_map` field as a JSON string, so you must parse the string before extracting the `endReason` key.

**Q: How should I judge whether an order completed normally?**

A: Do not rely on `order_status=FINISH` alone, because FINISH covers both normal completion and many closing scenarios. Check `endReason`: values `buyer_accept_goods` (buyer signed for receipt) and `buyer_accept_goods_timeout` (auto sign-for after timeout) indicate normal completion; other codes indicate specific closing reasons.

**Q: What does PAYMENT_PROCESSING mean for my integration?**

A: It means the payment is being processed by the payment institution (common during promotion events). If the payment ultimately fails, the order returns to the waiting-for-payment step; if it succeeds, the order advances to the risk control flow. Keep polling rather than assuming a final state.

**Q: How should I handle orders with status IN_CANCEL?**

A: Status 10 means the buyer has requested cancellation and the order is pending seller confirmation. Surface it for seller action and re-query the order detail after confirmation to obtain the final status and closing reason.

## Appendix: Complete Request/Response Examples

### Scenario: Order Completed by Buyer Receipt

  * **Scenario description:** The order reaches FINISH because the buyer signed for receipt.


  * **Request example:** query order detail via `aliexpress.trade.new.redefining.findorderbyid` with the target order ID.



Response example (key fields)

### Scenario: Order Closed by Risk Control

  * **Scenario description:** The order reaches FINISH due to risk control rejection.


  * **Key differences:** `endReason` is `risk_reject_closed` instead of a buyer-receipt code.



Response example (key fields)

---

## 中文原文

## 概述

本方案面向 AE Local（海外托管）业务场景下的订单与交易管理需求，指导 Partner 通过订单列表查询与订单详情查询接口，实现订单全生命周期的信息获取与状态跟踪。方案覆盖从订单创建、支付、风控审核、发货、收货到订单完结（含各类关闭原因）的完整链路，帮助 Partner 构建订单同步、状态流转判断及异常订单识别能力。

> **涉及的核心API：** `aliexpress.trade.seller.orderlist.get`、`aliexpress.trade.new.redefining.findorderbyid`

## 适用范围

维度| 适用范围  
---|---  
账号类型| AE Local（海外托管）卖家账号及已授权的 Partner/ISV  
国家/地区| 支持海外托管业务的所有国家/地区  
业务模式| 海外托管（AE Local）订单交易  
商品类型| 海外托管模式下的全部商品类型  
不适用| 跨境（CB）业务订单；非交易类接口（如物流、供应链等）  
  
## 前置条件

序号| 前置条件| 验证方式  
---|---|---  
1| Partner 已完成开放平台应用注册并获取 App Key 和 App Secret| 登录开放平台控制台查看应用状态  
2| 已获得卖家授权（access_token 有效）| 使用 access_token 调用任意已授权接口验证返回是否正常  
3| 已申请并获得「AE-Order & Transaction」类目下的接口权限| 在开放平台控制台确认接口权限列表中包含 `aliexpress.trade.seller.orderlist.get` 和 `aliexpress.trade.new.redefining.findorderbyid`  
4| 了解目标查询的时间范围和订单状态筛选条件| 根据业务需求确认查询参数  
  
## 业务流程

### 业务流程总览图

### 状态机说明

状态码| 状态枚举| 含义| 可流转至| 触发方式  
---|---|---|---|---  
1| PLACE_ORDER_SUCCESS| 下单成功（等待付款）| 2、10| 买家提交订单  
2| PAYMENT_PROCESSING| 支付处理中（因促销活动等，支付机构处理中；失败则回退到待付款，成功则进入风控流程）| 4、10| 买家发起支付  
3| WAIT_SELLER_EXAMINE_MONEY| 等待卖家确认金额（线下支付场景）| 4、10| 线下支付到账  
4| RISK_CONTROL| 风控审核中（已支付但未通过风控）| 5、6、10| 支付成功触发风控  
5| RISK_CONTROL_HOLD| 风控持续审核中| 6、10| 风控系统持续审查  
6| WAIT_SELLER_SEND_GOODS| 等待卖家发货（已支付且通过风控）| 7、8、10| 风控通过  
7| SELLER_PART_SEND_GOODS| 部分发货| 8、10| 卖家发出部分商品  
8| WAIT_BUYER_ACCEPT_GOODS| 等待买家收货（全部发货）| 9| 卖家全部发货  
9| FINISH| 订单完成（确认收货/关闭订单）| —| 买家确认收货或订单关闭  
10| IN_CANCEL| 订单取消中，等待卖家确认| 1、6、9| 买家发起取消  
  
## API调用链编排

> ⭐ 此模块为核心编排，描述 Partner 如何通过订单列表查询与订单详情查询两个接口完成订单信息获取与状态解析的完整调用链路。

### 主流程调用链

  * **步骤1** ：[aliexpress.trade.seller.orderlist.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST) — Partner 传入时间范围、订单状态等筛选条件，批量获取订单列表信息


  * **步骤2** ：开放平台返回符合条件的订单列表，包含订单ID、订单状态及分页信息，Partner 据此确定需要进一步查询详情的订单


  * **步骤3** ：[aliexpress.trade.new.redefining.findorderbyid](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST) — Partner 传入具体订单ID，获取单笔订单的完整详情


  * **步骤4** ：开放平台返回订单详情，包含订单状态、子订单列表及扩展信息（extend_map）


  * **步骤5** ：Partner 根据 `order_status` 字段判断当前业务分支；若状态为 `FINISH`，进一步解析子订单维度 `extend_map` 中的 `endReason` 字段，判断订单是正常完结还是因各类原因关闭



### 场景分支

场景| 说明| 特征字段差异  
---|---|---  
订单正常完结| 买家确认收货或超时自动确认| order_status=FINISH，endReason=buyer_accept_goods 或 buyer_accept_goods_timeout  
订单关闭（买家取消）| 买家主动取消订单| order_status=FINISH，endReason 为 buyer 系列关闭码  
订单关闭（系统自动）| 超时、风控、平台介入等系统关闭| order_status=FINISH，endReason 为系统/风控/平台系列关闭码  
订单取消中| 买家发起取消，等待卖家确认| order_status=IN_CANCEL  
  
## 业务规则

### 核心业务规则

规则项| 规则说明| 违反后果  
---|---|---  
订单状态判断| 必须通过 `order_status` 字段判断订单当前所处阶段，不同状态对应不同的业务处理逻辑| 状态误判导致业务流程错误  
完结原因判断| 当 `order_status=FINISH` 时，必须进一步解析 `endReason` 区分正常完结与各类关闭原因，不能仅凭状态判断| 无法区分正常完成与异常关闭  
endReason 获取方式| `endReason` 位于子订单列表（child_order_list）维度的扩展信息 `extend_map` 中，值为 JSON 字符串，需解析后获取| 解析失败导致无法获取关闭原因  
列表查询与详情查询配合| 先通过列表接口批量获取订单，再通过详情接口获取单笔订单完整信息| 直接调用详情接口无法批量同步  
  
### 关键枚举值业务规则表

枚举值| 含义| 业务处理差异| 是否影响分支  
---|---|---|---  
PLACE_ORDER_SUCCESS (1)| 下单成功，等待付款| 无需卖家操作，等待买家支付| 是（返回调用链）  
PAYMENT_PROCESSING (2)| 支付处理中| 等待支付机构处理结果，可能回退或前进| 是（返回调用链）  
WAIT_SELLER_EXAMINE_MONEY (3)| 等待卖家确认金额| 线下支付场景，需卖家确认| 是（返回调用链）  
RISK_CONTROL (4)| 风控审核中| 已支付未过风控，等待审核结果| 是（返回调用链）  
RISK_CONTROL_HOLD (5)| 风控持续审核| 继续等待风控结果| 是（返回调用链）  
WAIT_SELLER_SEND_GOODS (6)| 等待卖家发货| 卖家需安排发货| 是（返回调用链）  
SELLER_PART_SEND_GOODS (7)| 部分发货| 卖家需完成剩余商品发货| 是（返回调用链）  
WAIT_BUYER_ACCEPT_GOODS (8)| 等待买家收货| 等待买家确认收货或超时自动确认| 是（返回调用链）  
FINISH (9)| 订单完成| 需解析 endReason 判断完结类型| 是（返回调用链）  
IN_CANCEL (10)| 取消中| 等待卖家确认取消| 是（返回调用链）  
  
### 关键字段规则

字段| 规则说明  
---|---  
order_status| 订单主状态字段，取值为 1-10 的整数，对应上述状态机  
endReason| 订单完结/关闭原因码，位于子订单 `extend_map` 中，格式为 JSON 字符串，如 `{"endReason":"risk_reject_closed", "key1":"value1"}`；仅在 order_status=FINISH 时有意义  
extend_map| 子订单维度扩展信息，值为 JSON 字符串，需进行 JSON 解析后提取 endReason  
  
## 特殊场景与异常处理

### COD订单关闭

**场景描述：** 货到付款（COD）订单因各类异常被系统关闭。

**处理要点：**

  * COD 订单关闭有专属关闭码，Partner 需识别以下关闭码并做对应处理：


  * `cod_pre_payment_failure`：预付款订单失败关闭


  * `cco_audit_timeout`：CCO 审核超时


  * `cco_audit_rejection`：发货审核-CCO 审核失败


  * `cco_audit_buyer_unreachable`：发货审核-CCO 联系买家失败


  * `fulfillment_cod_batch_exception`：履约单-COD 批量异常


  * `fulfillment_short_ship_cco_confirmed`：履约少发-CCO 确认


  * `fulfillment_short_ship_buyer_unreachable`：履约少发-联系买家失败


  * `fulfillment_shipped_close_ipay_acquire_failed`：发货后关闭-iPay 收单失败拦截


  * `fulfillment_shipped_close_buyer_refuse`：发货后关闭-买家拒收



### 买家主动取消订单

**场景描述：** 买家因各种原因主动发起订单取消。

**处理要点：**

  * 买家取消的 endReason 包括：`buyerCannotPayment`（无法支付）、`buyerChangeCoupon`（修改优惠券）、`buyerChangeLogistic`（修改物流方式）、`buyerChangeMailAddress`（修改地址）、`buyerDonotwantOrder`（不想要了）、`buyerWantChangeProduct`（更换商品）、`otherReasons`（其他）、`sellerRiseOrderAmount`（卖家涨价）、`sellerDidnotuseBuyerLogisticType`（卖家未按路线发货）、`buyerCannotContactSeller`（联系不上卖家）、`productNotEnough`（库存不足）、`freightCommitDayNotMatch`（运费承诺时间不匹配）


  * 对应的订单关闭码统一为 `buyer_cancel_notpay_order_reminder`


  * Partner 可根据具体 endReason 分析取消原因，优化运营策略



### 系统自动关闭订单

**场景描述：** 因超时、风控、平台介入等原因系统自动关闭订单。

**处理要点：**

  * **交易超时关闭：** `buyer_pay_timeout`（买家支付超时）、`seller_check_pay_timeout`（商家验款超时）、`seller_reject_pay_amount`（卖家拒绝验款）、`seller_send_goods_timeout`（发货超时）、`partial_shipping_overtime_closed`（部分发货超时）


  * **逆向交易关闭：** `chargeback_buyer_win_system_closed`（发货前买家拒付胜诉）、`in-sale-return-close-order`（纠纷中）


  * **CRO风控关闭：** `risk_reject_closed`（风控拒绝）、`security_close`（iPay交易风险）、`security_close1`（促销关闭）、`security_close2`（恶意行为）、`security_close3`（制裁）、`security_close4`（卖家风险）、`security_close5`（韩国姓名一致性校验）、`security_close6`（发货后风控）、`security_close7`（发货前价补风控）、`security_close8`（发货后虚假发货报关）、`security_close9`/`security_close0`（发货后价补风控）


  * **CCO关闭：** `bops_manual_cancel`（CCO人工取消）


  * **其他：** `buyer_accept_goods`（买家签收）、`buyer_accept_goods_timeout`（超时自动签收）、`cancel_order_close_trade`（买家取消商家同意）等



### endReason 解析方式

**场景描述：** Partner 需要从订单详情中正确提取 endReason 字段。

**处理要点：**

  * endReason 位于子订单列表（child_order_list）维度的 `extend_map` 字段中


  * `extend_map` 的值为 JSON 字符串，需先进行 JSON 反序列化


  * 仅在 `order_status=FINISH` 时解析 endReason 才有业务意义



extend_map 解析示例

解析步骤：

  1. 获取 `extend_map` 字段值（字符串类型）


  2. 对该字符串进行 JSON 解析


  3. 从解析结果中提取 `endReason` 字段


  4. 根据 endReason 值匹配关闭原因分类



## 相关API索引

接口名称| 请求方法| 简要用途  
---|---|---  
[aliexpress.trade.seller.orderlist.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.seller.orderlist.get&methodType=GET/POST)| GET/POST| **批量查询订单列表信息，支持按时间范围和订单状态筛选**  
[ aliexpress.trade.new.redefining.findorderbyid](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)| GET/POST| **根据订单ID查询单笔订单详情，包含状态、子订单及扩展信息**  
  
##  测试流程

步骤| 测试动作| 验证方式  
---|---|---  
1| 使用有效 access_token 调用 `aliexpress.trade.seller.orderlist.get`，传入合理的时间范围| 确认返回订单列表数据，包含订单ID和订单状态字段  
2| 从返回列表中选取一笔订单，调用 `aliexpress.trade.new.redefining.findorderbyid` 查询详情| 确认返回完整订单详情，包含 order_status 字段  
3| 验证不同状态订单的 order_status 值是否与状态机定义一致| 对比返回的 order_status 值（1-10）与预期状态  
4| 选取一笔 FINISH 状态订单，解析 extend_map 中的 endReason| 确认能正确解析出 endReason 字段值  
5| 验证各关闭原因码（买家取消、系统关闭、风控关闭等）的 endReason 值| 确认返回的关闭码与文档定义一致  
  
> **注意：** 测试环境中的订单数据可能有限，建议覆盖多种订单状态进行测试；若测试环境无法构造特定状态的订单，请在预发或生产环境使用真实订单验证。接口调用频率请遵守开放平台限流规则。

## FAQ

**Q：如何区分订单是正常完结还是异常关闭？**

A：当 `order_status=FINISH` 时，需进一步解析子订单 `extend_map` 中的 `endReason` 字段。若 endReason 为 `buyer_accept_goods`（买家签收）或 `buyer_accept_goods_timeout`（超时自动签收），则为正常完结；其他关闭码则对应各类异常或主动关闭场景。

**Q：endReason 字段在哪个层级获取？**

A：endReason 位于子订单列表（child_order_list）维度的 `extend_map` 字段中，该字段值为 JSON 字符串，需进行 JSON 解析后提取。

**Q：订单列表查询和订单详情查询的使用场景有何不同？**

A：`aliexpress.trade.seller.orderlist.get` 用于批量获取订单列表，适合订单同步和状态概览场景；`aliexpress.trade.new.redefining.findorderbyid` 用于获取单笔订单的完整详情（含子订单和扩展信息），适合订单详情展示和关闭原因分析场景。建议先通过列表接口获取订单ID，再通过详情接口获取完整信息。

**Q：PAYMENT_PROCESSING 状态会持续多久？**

A：该状态表示支付机构正在处理支付（通常因促销活动触发）。若最终支付失败，订单会回退到待付款状态；若支付成功，则进入风控审核流程。Partner 无需在此状态做特殊操作，等待状态流转即可。

**Q：COD 订单的关闭原因与普通订单有何不同？**

A：COD（货到付款）订单有专属的关闭原因码（如 `cod_pre_payment_failure`、`fulfillment_cod_batch_exception` 等），这些关闭码不会出现在普通订单中。Partner 在处理 COD 订单时需额外关注这些关闭码。

## 附录：完整请求/响应示例

### 订单列表查询

**场景描述：** Partner 按时间范围批量查询订单列表。

请求示例

响应示例

### 订单详情查询（含 endReason 解析）

**场景描述：** Partner 查询单笔已完结订单详情，解析关闭原因。

**关键差异点：**

  * 需传入具体订单ID


  * 返回包含子订单列表及 extend_map 扩展信息


  * 需解析 extend_map 获取 endReason



请求示例

响应示例

### 风控关闭订单示例

**场景描述：** 订单因风控拒绝被关闭，Partner 识别关闭原因。

**关键差异点：**

  * endReason 为 `risk_reject_closed`，属于 CRO 风控关闭类别


  * Partner 应记录此类关闭并避免重复发货



响应示例（extend_map 部分）
