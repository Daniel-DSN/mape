# Order status explanation

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1691
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Order and Fulfill / Order Status Explanation
- **docId**: 1691
- **Author**: 伊忱
- **Last modified**: 2024-08-26 20:42:23
- **Views**: 2762

---

# Trade order details query

API [aliexpress.trade.new.redefining.findorderbyid](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0cGUhtEE#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST)

# Order status

  
| **order_status**| **status explanation**  
---|---|---  
1| PLACE_ORDER_SUCCESS| order creating success（waiting for the payment)  
2| PAYMENT_PROCESSING| payment processing(payment is processing by the payment institution due to promotion event. If it fails in the end, it will be returned to payment waiting step. If it succeeds, it will further advance the risk control hold process.  
3| WAIT_SELLER_EXAMINE_MONEY| Waiting for the seller to confirm the amount (offline payment scenario)  
4| RISK_CONTROL| Under risk control (paid but not yet passed risk control)  
5| RISK_CONTROL_HOLD| Risk control is ongoing  
6| WAIT_SELLER_SEND_GOODS| Waiting for the seller to ship the goods (paid and passed risk control)  
7| SELLER_PART_SEND_GOODS| Partial delivery  
8| WAIT_BUYER_ACCEPT_GOODS| Waiting for the buyer to receive the goods (all shipped)  
9| FINISH| Order completed (confirm receipt/close order)  
10| IN_CANCEL| The order is being cancelled, pending confirmation from the seller  
  
# Reason for order closing

There are many reasons for order closing scenarios, so if you just want to judge whether the order is completed normally, you can decide it through the specific endReason code.

**endReason**| **expalanation**  
---|---  
buyer_accept_goods| Buyer has signed for receipt  
buyer_accept_goods_timeout| Automatically sign for timeout  
  
The endReason of other order completion status can be checked by the order code corresponding to various scenarios.

  


# How to get endReason

The endReason of the child order completion reason can be obtained by parsing the child_order_list dimension extended information extend_map queried by the parsing interface. The value is a jsonString.

Under the case when orderStatus=FINISH can parse the endReason 

"extend_map": "{\"endReason\":\"risk_reject_closed\", \"key1\":\"value1\"}"

  


# COD order-closing

order-closing code| scenario   
---|---  
cod_pre_payment_failure| Prepayment order failed to close the order   
cco_audit_timeout| CCO audit timeout order   
cco_audit_rejection| Shipping audit-CCO audit failed   
cco_audit_buyer_unreachable| Shipping review-CCO failed to contact the buyer   
fulfillment_cod_batch_exception| Fulfillment order-COD batch exception order  
fulfillment_short_ship_cco_confirmed| Fulfillment with fewer orders - CCO confirmed  
fulfillment_short_ship_buyer_unreachable| Fulfillment is short - CCO failed to contact the buyer  
fulfillment_shipped_close_ipay_acquire_failed| Close order after fulfillment and delivery - iPay acquisition failure interception   
fulfillment_shipped_close_buyer_refuse| Close order after fulfillment and delivery - buyer refuses to sign Fulfillment   
  
  


# Oreder-closing by buyer

endReason| order-closing code| scenario   
---|---|---  
buyerCannotPayment| buyer_cancel_notpay_order_reminder| Buyer's order: Unable to pay (not paid)  
buyerChangeCoupon| buyer_cancel_notpay_order_reminder| Buyer custom order: modify coupon(not paid)  
buyerChangeLogistic| buyer_cancel_notpay_order_reminder| Buyer's customs order: Modify logistics method (not paid)  
buyerChangeMailAddress| buyer_cancel_notpay_order_reminder| Buyer custom order: modify address(not paid)  
buyerDonotwantOrder| buyer_cancel_notpay_order_reminder| Buyer's order: No more wanted (unpaid & paid)  
buyerWantChangeProduct| buyer_cancel_notpay_order_reminder| Buyer's order: replacement product (unpaid)  
otherReasons| buyer_cancel_notpay_order_reminder| Buyer’s order: Others (unpaid & paid)  
sellerRiseOrderAmount| buyer_cancel_notpay_order_reminder| Buyer closes order: Seller increases price (paid)  
sellerDidnotuseBuyerLogisticType| buyer_cancel_notpay_order_reminder| Buyer closes order: Seller does not ship according to route (paid)  
buyerCannotContactSeller| buyer_cancel_notpay_order_reminder| Buyer closes order: Buyer cannot contact seller (paid)  
productNotEnough| buyer_cancel_notpay_order_reminder| Buyer's order: Insufficient goods (not paid)  
freightCommitDayNotMatch| buyer_cancel_notpay_order_reminder| Freight commitment time mismatch(paid)  
  
# The system automatically closes orders

# Order-closing by Transaction

order-closing code| scenario   
---|---  
buyer_pay_timeout| Buyer payment timeout  
seller_check_pay_timeout| Merchants automatically close orders after payment verification times out  
seller_reject_pay_amount| The seller refuses to verify the payment and the order is automatically closed  
seller_send_goods_timeout| Merchants automatically close orders after delivery timeout  
partial_shipping_overtime_closed| The seller's partial delivery timeout  
  
# Order-closing by reverse Transaction

order-closing code| scenario   
---|---  
chargeback_buyer_win_system_closed| The buyer initiated a chargeback before shipment and won the lawsuit to close the order  
in-sale-return-close-order| Dispute over  
  
# Order-closing by CRO risk

order-closing code| scenario   
---|---  
risk_reject_closed| risk control closing  
security_close| ipay transaction risk  
security_close1| promotion closing  
security_close2| Malicious action closing  
security_close3| sanction closing  
security_close4| seller risk closing  
security_close5| Name consistency check (Korea)  
security_close6| risk control Closing after shipment   
security_close7| Pre-shipment price subsidy risk control  
security_close8| Fake shipment customs declaration after shipment  
security_close9|  price subsidy risk control after shipment   
security_close0| price subsidy risk control after shipment  
  
# Order-closing by CCO

order-closing code| scenario   
---|---  
bops_manual_cancel| CCO  
  
  


  


**Other reason**

order-closing code| scenario   
---|---  
otherreason|   
  
buyer_accept_goods| Buyer has signed for receipt  
buyer_accept_goods_timeout| Buyers automatically sign after timeout  
·| Merchants automatically close orders after payment verification times out  
manual_check_pay_failure| Merchants automatically close orders after payment verification times out  
buyer_cancel_group_after_pay| Buyer proactively cancels paid order  
buyer_cancel_notpay_order| Buyer proactively cancels unpaid order  
buyer_cancel_order_in_risk| Buyer proactively cancels unpaid order  
buyer_cancel_presell_after_pay| Buyer proactively cancels paid order  
seller_account_closed| Seller account has been closed  
recharge_failed_close| For orders such as mobile phone recharge, if the system fails to recharge, the order will be automatically closed  
in-sale-return-close-order| Dispute over  
AER_security_close| Security risk control  
COD cancel|   
  
cco_bops_manual_close| Buyers make complaints online and customer service handles them via BOPs  
cco_chatting_window_close| Xiaohe Robot: close orders via interface  
bops_arbitration|   
  
bops_buyer_seller_offline_reached|   
  
bops_close_order_and_refund|   
  
bops_manual_cancel-close|   
  
bops_manual_cancel-cancel|   
  
bopsCancel|   
  
bops_manual_full_refund|   
  
bops_manual_loan|   
  
bops_manual_part_refund|   
  
bops_mb_issue_refund|   
  
bops_no_authorization_charge_back|   
  
bops_other_reason|   
  
bops_pp_issue_refund|   
  
bops_risk_cancel_amount|   
  
bops_seller_not_send_goods|   
  
bops_seller_report_risk_trade|   
  
seller_accept_goods| The seller receives the return order  
cancel_order_close_trade| Buyer cancels, merchant agrees  
buyer_accept_issue_no_goods_return|   
  
buyer_cancel_arbi|   
  
buyer_cancel_order_when_reject|   
  
buyer_make_order_timeout|   
  
buyer_response_timeout|   
  
seller_accept_issue_no_goods_return|   
  
seller_cancel_accept_goods|   
  
seller_cancel_arbi|   
  
seller_check_goods_timeout|   
  
seller_response_issue_timeout|   
  
chargeback_close_order|   
  
chargeback_finish_order|   
  
credit_check_failed|   
  
I don’t want this order anymore|   
  
moneybook_reject_closed|   
  
normal_end|   
  
payment_capture_fail_closed|   
  
paypal_reject_closed|   
  
send_goods_timeout_close_order|   
  
timeout_close_waiting_send_goods_order|   
  
ae_emergency_response_close|   
  
update_wh_order_no_ralationship|   
  
none|   
  
group_failure|   
  
cancelnow|   
  
other|   
  
higherprice|   
  
processinglong|   
  
differentshipping|   
  
overseas|   
  
nostock|   
  
  
  


#
