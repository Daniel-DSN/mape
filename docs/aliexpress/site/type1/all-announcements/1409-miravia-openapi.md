# Miravia OpenAPI

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1409
- **Section**: All Announcements
- **docId**: 1409
- **Author**: WB01692671
- **Last modified**: 2023-09-01 10:40:41
- **Views**: 5572

---

On 30 August 2023, Miravia will go live with the ability to process order cancellation requests on the seller side, primarily for user initiated order cancellations after 'Ready to Ship', and on the buyer side after 'Ready to Ship'. The ability to cancel orders after Ready to Ship on the buyer's side will be available at a later date. Developers are encouraged to complete docking before the end of September to avoid fulfilment issues and merchant losses when the buyer-side functionality goes live.

Order cancellation request need seller to agree/reject:

1\. When seller agree, or if the order is not processed within 48 working hours, this order will be canceled successfully, and the relevant amount will be refunded to user;

2\. When seller reject and input the necessary reason, order cancellation request will be rejected, in the meantime, continue to the fulfillment process.

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1692242181804-a628eecc-8b4b-4922-b429-d80e25c847dc_1693382896915__yr3D.png)

1\. Get order cancellation request informations

You can get order cancellation request informations by 'GetOrderItems' and 'GetMultipleOrderItems', with the parameter ‘status’:

When status=to_respond, the order cancellation request is waiting seller to respond.

When status=rejected, the order cancellation request has been rejected by seller.

When status=canceled, the order cancellation request has been agreed by seller.

  


  


2\. Process order cancellation request

When you operate the request of agreeing to cancel the order, you will call interface: /order/reverse/canApplyCancellationForSeller，whose parameters of canCancel is true.

  


When you operate the request of refusing to cancel the order, you will use the same interface: /order/reverse/canApplyCancellationForSeller, whose parameters of canCancel is false.

  


Note: When you operate the request of refusing to cancel an order, you need to pass in the reason for the rejection. To get reasons of rejection uses the interface: /order/reverse/reason/list.

  


Please refer to the interface documentation for the above interfaces.

  


How to test?

You need to provide a test buyer ID or order number for our technical team. After the configuration is completed, you can perform corresponding tests.

---

## 中文原文

2023年8月30日，Miravia平台已上线卖家端处理取消订单请求的能力，主要针对用户在‘商家准备发货’后发起的订单取消申请，买家端在‘商家准备发货’后的订单取消能力上线时间待进一步通知。请各位开发者于九月下旬前完成对接，避免买家端能力上线后，造成履约问题及商家资损。

取消订单申请需要卖家进行同意/拒绝操作：

1.当卖家同意，或48个小时内没有处理，该笔订单将被成功取消，相关金额将退回给用户；

2.当卖家拒绝，并输入必填理由，该笔订单取消申请将被拒绝，订单将继续完成履约流程。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1692242157524-df77a8c9-586a-48d3-b629-89cb6cd78f32_1693383258774__5fHv.png)

一、获取用户取消订单申请信息

可通过‘查询Miravia订单列表’接口，参数order_status获取‘用户取消订单申请’的相关订单类型：

当order_status=waitSellerConfirmCancel，订单取消申请待处理。订单处理有时间限制，超时未处理，将视为卖家同意取消，最后处理时间点可通过cancel_confirm_timeout获得。

当order_status=rejectBuyerCancel，订单取消申请已被卖家拒绝

当order_status=orderCancelled，订单取消申请已被卖家同意

  


二、处理用户取消订单申请

当操作同意取消订单时，调用接口 arise.reverse.order.cancel.response，参数中的action：agreeCancel

当操作拒绝取消订单时，同样使用接口arise.reverse.order.cancel.response, 参数中的action：refuseCancel

  


需要注意：拒绝取消订单时，需要传入拒绝原因。 拒绝原因的获取需要使用接口 arise.reverse.order.reason.list

需要注意2：处理用户取消订单申请时（无论同意/拒绝），都需要传入trade_order_id（主订单号）及主订单号下所有order_status=waitSellerConfirmCancel的子订单号（trade_orderline_id），同一个主订单下的子订单号的集合需要一次性传入，不能分多几次执行同意/拒绝。

  


以上接口使用见接口文档。

如何测试？

需要提供一个测试买家的ID或订单号给到我们技术部。配置好后可进行对应的测试。
