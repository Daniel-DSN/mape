# Trade order details query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 546

## Overview

Trade order details query. The order status is given a new value RISK_CONTROL which means that the order is under risk control for 24 hours, starting from the completion of the buyer's online payment and lasting for 24 hours.

- **Last modified**: 2022-03-31 10:08:09
- **Views**: 45577
- **Auth type**: 1
- **Path**: `aliexpress.trade.new.redefining.findorderbyid`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `seller_channel_id` | String | no | seller channel id |
| `param1` | Object | no | Detailed reference is as follows |
| `param1.need_local_address` | Boolean | no | need local address |
| `param1.ext_info_bit_flag` | Number | no | The extended information currently supports dispute information, loan information, logistics information, buyer information and refund information, corresponding to binary bits 1, 2, 3, 4, and 5 respectively. For example, to query only dispute information and logistics information, extInfoBitFlag=10100; leaving this field blank means returning all information. |
| `param1.field_list` | String | no | Not supported yet |
| `param1.order_id` | Number | yes | order id |
| `param1.show_id` | String | no | Not supported yet |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `time_stamp` | String | no | time stamp |
| `target` | Object | no | order details |
| `target.retail_sales_tax` | Object | no | retail sales tax |
| `target.retail_sales_tax.currency_code` | String | no | currency |
| `target.retail_sales_tax.amount` | String | no | amount |
| `target.oaid` | String | no | encrypt oaid |
| `target.semi_ship_estimated_revenue` | String | no | semi ship estimated revenue |
| `target.self_ship_estimated_revenue` | String | no | self ship estimated revenue |
| `target.semi_switch_ship_deadline` | String | no | semi_switch ship deadline |
| `target.original_template_setting_fee` | String | no | original template setting fee |
| `target.extend_map` | String | no | order extend map |
| `target.new_seller_order_amount` | Object | no | New seller perspective on order amount, consistent with merchant backend amount |
| `target.new_seller_order_amount.currency_code` | String | no | currency code |
| `target.new_seller_order_amount.amount` | String | no | amount |
| `target.actual_fee` | Object | no | buyer order amount |
| `target.actual_fee.currency_code` | String | no | currency code |
| `target.actual_fee.amount` | String | no | amount |
| `target.payment_amount` | Object | no | buyer payment amount |
| `target.payment_amount.currency_code` | String | no | currency code |
| `target.payment_amount.amount` | String | no | amount |
| `target.adjust_fee` | Object | no | order price adjustment amount |
| `target.adjust_fee.currency_code` | String | no | currency code |
| `target.adjust_fee.amount` | String | no | amount |
| `target.promotion_fee` | Object | no | store discount amount |
| `target.promotion_fee.currency_code` | String | no | currency code |
| `target.promotion_fee.amount` | String | no | amount |
| `target.include_tax_fee` | Object | no | price including VAT |
| `target.include_tax_fee.currency_code` | String | no | currency code |
| `target.include_tax_fee.amount` | String | no | amount |
| `target.buyer_signer_fullname` | String | no | buyer signer fullname |
| `target.buyerloginid` | String | no | buyer login id |
| `target.child_order_ext_info_list` | Object[] | no | product information |
| `target.child_order_ext_info_list.sku_id` | String | no | sku id |
| `target.child_order_ext_info_list.product_id` | Number | no | product id |
| `target.child_order_ext_info_list.product_name` | String | no | product name |
| `target.child_order_ext_info_list.quantity` | Number | no | quantity |
| `target.child_order_ext_info_list.sku` | String | no | sku |
| `target.child_order_ext_info_list.unit_price` | Object | no | product unit price |
| `target.child_order_ext_info_list.unit_price.amount` | String | no | amount (mount=cent/cent_factor) |
| `target.child_order_ext_info_list.unit_price.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_ext_info_list.unit_price.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_ext_info_list.unit_price.currency` | Object | no | currency |
| `target.child_order_ext_info_list.unit_price.currency.currency_code` | String | no | currency code |
| `target.child_order_ext_info_list.unit_price.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_ext_info_list.unit_price.currency.display_name` | String | no | currency display name |
| `target.child_order_ext_info_list.unit_price.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_ext_info_list.unit_price.currency.symbol` | String | no | currency symbol |
| `target.child_order_ext_info_list.unit_price.currency_code` | String | no | currenct code |
| `target.child_order_ext_info_list.category_id` | String | no | category id |
| `target.refund_info` | Object | no | refund information |
| `target.refund_info.refund_cash_amt` | Object | no | refund cash amount (excluding coupon) |
| `target.refund_info.refund_cash_amt.amount_str` | String | no | deprecated fields, try to use the amount field |
| `target.refund_info.refund_cash_amt.amount` | String | no | refund cash amount (excluding coupon) |
| `target.refund_info.refund_cash_amt.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.refund_info.refund_cash_amt.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.refund_info.refund_cash_amt.currency` | Object | no | currency |
| `target.refund_info.refund_cash_amt.currency.currency_code` | String | no | currency code |
| `target.refund_info.refund_cash_amt.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.refund_info.refund_cash_amt.currency.display_name` | String | no | currency display name |
| `target.refund_info.refund_cash_amt.currency.numeric_code` | Number | no | currency numeric code |
| `target.refund_info.refund_cash_amt.currency.symbol` | String | no | currency symbol |
| `target.refund_info.refund_cash_amt.currency_code` | String | no | currency code |
| `target.refund_info.refund_coupon_amt` | Object | no | refund coupon amount |
| `target.refund_info.refund_coupon_amt.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.refund_info.refund_coupon_amt.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.refund_info.refund_coupon_amt.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.refund_info.refund_coupon_amt.currency` | Object | no | currency |
| `target.refund_info.refund_coupon_amt.currency.currency_code` | String | no | currency code |
| `target.refund_info.refund_coupon_amt.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.refund_info.refund_coupon_amt.currency.display_name` | String | no | currency display name |
| `target.refund_info.refund_coupon_amt.currency.numeric_code` | Number | no | currency numeric code |
| `target.refund_info.refund_coupon_amt.currency.symbol` | String | no | currency symbol |
| `target.refund_info.refund_coupon_amt.currency_code` | String | no | currency code |
| `target.refund_info.refund_reason` | String | no | reason for refund |
| `target.refund_info.refund_status` | String | no | Refund status: waiting for refund wait_refund, refund successful refund_ok, refund cancellation refund_cancel, close, refund frozen refund_frozen |
| `target.refund_info.refund_time` | String | no | refund time (this time is US Pacific Time) |
| `target.refund_info.refund_type` | String | no | refund type: after-sales refundc, sale refund sale_refund, compensation refund payout_refund, , Taobao agency sales guarantee refund: "consignment_guarantee_pay_refund", paypal investment compensation: "paypal_payout", extended warranty after-sales refund: "extended_warranty_refund", PAYPAL Initiate refund recovery: "paypal_recover_refund", refund after advance loan: "pre_loan_refund", recovery type: "recovery_refund", PAYPAL initiate refund: "paypal_issue_refund", guaranteed refund: "guarantee_pay_refund" |
| `target.child_order_list` | Object[] | no | child order list |
| `target.child_order_list.afflicate_fee_rate` | String | no | afflicate fee rate |
| `target.child_order_list.child_issue_info` | Object | no | child issue info |
| `target.child_order_list.child_issue_info.issue_model` | String | no | issue model |
| `target.child_order_list.child_issue_info.issue_status` | String | no | issue status |
| `target.child_order_list.child_issue_info.issue_time` | String | no | issue time |
| `target.child_order_list.child_order_id` | String | no | child order id |
| `target.child_order_list.escrow_fee_rate` | String | no | escrow fee rate |
| `target.child_order_list.frozen_status` | String | no | frozen status (NO_FROZEN: not frozen; IN_FROZEN: freezing) |
| `target.child_order_list.fund_status` | String | no | fund status (NOT_PAY: pending payment; PAY_SUCCESS: payment successful) |
| `target.child_order_list.id` | Number | no | order id |
| `target.child_order_list.init_order_amt` | Object | no | original total amount of order |
| `target.child_order_list.init_order_amt.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.init_order_amt.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.init_order_amt.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.init_order_amt.currency` | Object | no | currency |
| `target.child_order_list.init_order_amt.currency.currency_code` | String | no | currency code |
| `target.child_order_list.init_order_amt.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.init_order_amt.currency.display_name` | String | no | currency display name |
| `target.child_order_list.init_order_amt.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.init_order_amt.currency.symbol` | String | no | currency symbol |
| `target.child_order_list.init_order_amt.currency_code` | String | no | currency code |
| `target.child_order_list.issue_status` | String | no | issue status |
| `target.child_order_list.loan_info` | Object | no | child loan info |
| `target.child_order_list.loan_info.loan_amount` | Object | no | child loan amount |
| `target.child_order_list.loan_info.loan_amount.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.loan_info.loan_amount.amount_str` | String | no | deprecated fields, try to use the amount field |
| `target.child_order_list.loan_info.loan_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.loan_info.loan_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.loan_info.loan_amount.currency` | Object | no | currency |
| `target.child_order_list.loan_info.loan_amount.currency.currency_code` | String | no | currency code |
| `target.child_order_list.loan_info.loan_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.loan_info.loan_amount.currency.display_name` | String | no | currency display name |
| `target.child_order_list.loan_info.loan_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.loan_info.loan_amount.currency.symbol` | String | no | currency symbol |
| `target.child_order_list.loan_info.loan_amount.currency_code` | String | no | currency code |
| `target.child_order_list.loan_info.loan_time` | String | no | loan time (this time is US Pacific Time) |
| `target.child_order_list.logistics_amount` | Object | no | logistics amount |
| `target.child_order_list.logistics_amount.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.logistics_amount.amount_str` | String | no | deprecated fields, try to use the amount field |
| `target.child_order_list.logistics_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.logistics_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.logistics_amount.currency` | Object | no | currency |
| `target.child_order_list.logistics_amount.currency.currency_code` | String | no | currency code |
| `target.child_order_list.logistics_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.logistics_amount.currency.display_name` | String | no | currency display name |
| `target.child_order_list.logistics_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.logistics_amount.currency.symbol` | String | no | currency symbol |
| `target.child_order_list.logistics_amount.currency_code` | String | no | currency code |
| `target.child_order_list.logistics_type` | String | no | logistics type, the logistics method chosen by the buyer |
| `target.child_order_list.lot_num` | Number | no | how many products does each piece or lot correspond to |
| `target.child_order_list.order_sort_id` | Number | no | child order serial number, used for sub-order shipping, that is, sub_trade_order_index |
| `target.child_order_list.order_status` | String | no | order status: PLACE_ORDER_SUCCESS: Waiting for buyer's payment; IN_CANCEL: Buyer applies for cancellation; WAIT_SELLER_SEND_GOODS: Waiting for your shipment; SELLER_PART_SEND_GOODS: Partial shipment; WAIT_BUYER_ACCEPT_GOODS: Waiting for buyer's receipt; FUND_PROCESSING: Buyer and seller reach agreement, funds are being processed; IN_ISSUE : Contains orders in dispute; IN_FROZEN: Orders in freeze; WAIT_SELLER_EXAMINE_MONEY: Waiting for your confirmation of the amount; RISK_CONTROL: The order is under risk control for 24 hours, starting after the buyer completes online payment, and lasting for 24 hours. |
| `target.child_order_list.product_attributes` | String | no | product extended attributes, skuid, etc. |
| `target.child_order_list.product_count` | Number | no | product count |
| `target.child_order_list.product_id` | Number | no | product id |
| `target.child_order_list.product_name` | String | no | product name |
| `target.child_order_list.product_price` | Object | no | product price |
| `target.child_order_list.product_price.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.product_price.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.product_price.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.product_price.currency` | Object | no | currency |
| `target.child_order_list.product_price.currency.currency_code` | String | no | currency code |
| `target.child_order_list.product_price.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.product_price.currency.display_name` | String | no | currency display name |
| `target.child_order_list.product_price.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.product_price.currency.symbol` | String | no | currency symbol |
| `target.child_order_list.product_price.currency_code` | String | no | currency code |
| `target.child_order_list.product_standard` | String | no | product standard (deprecated) |
| `target.child_order_list.product_unit` | String | no | produc unit |
| `target.child_order_list.refund_info` | Object | no | child order refund information |
| `target.child_order_list.refund_info.refund_cash_amt` | Object | no | refund cash amount (excluding coupon) |
| `target.child_order_list.refund_info.refund_cash_amt.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.refund_info.refund_cash_amt.amount_str` | String | no | deprecated fields, try to use the amount field |
| `target.child_order_list.refund_info.refund_cash_amt.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.refund_info.refund_cash_amt.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.refund_info.refund_cash_amt.currency` | Object | no | currency |
| `target.child_order_list.refund_info.refund_cash_amt.currency.currency_code` | String | no | currency code |
| `target.child_order_list.refund_info.refund_cash_amt.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.refund_info.refund_cash_amt.currency.display_name` | String | no | currency display name |
| `target.child_order_list.refund_info.refund_cash_amt.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.refund_info.refund_cash_amt.currency.symbol` | String | no | currency symbol |
| `target.child_order_list.refund_info.refund_cash_amt.currency_code` | String | no | currency code |
| `target.child_order_list.refund_info.refund_coupon_amt` | Object | no | refund coupon amount |
| `target.child_order_list.refund_info.refund_coupon_amt.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.child_order_list.refund_info.refund_coupon_amt.amount_str` | String | no | deprecated fields, try to use the amount field |
| `target.child_order_list.refund_info.refund_coupon_amt.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.child_order_list.refund_info.refund_coupon_amt.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.child_order_list.refund_info.refund_coupon_amt.currency` | Object | no | currency |
| `target.child_order_list.refund_info.refund_coupon_amt.currency.currency_code` | String | no | currency code |
| `target.child_order_list.refund_info.refund_coupon_amt.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.child_order_list.refund_info.refund_coupon_amt.currency.display_name` | String | no | currency display name |
| `target.child_order_list.refund_info.refund_coupon_amt.currency.numeric_code` | Number | no | currency numeric code |
| `target.child_order_list.refund_info.refund_coupon_amt.currency.symbol` | String | no | currency code |
| `target.child_order_list.refund_info.refund_coupon_amt.currency_code` | String | no | currency code |
| `target.child_order_list.refund_info.refund_reason` | String | no | refund reason |
| `target.child_order_list.refund_info.refund_status` | String | no | refund status: waiting for refund wait_refund, refund successful refund_ok, refund cancellation refund_cancel, close, refund frozen refund_frozen |
| `target.child_order_list.refund_info.refund_time` | String | no | refund time (this time is US Pacific Time) |
| `target.child_order_list.refund_info.refund_type` | String | no | refund type: after-sales refund, sale refund sale_refund, compensation refund payout_refund, , Taobao agency sales guarantee refund: "consignment_guarantee_pay_refund", paypal investment compensation: "paypal_payout", extended warranty after-sales refund: "extended_warranty_refund", PAYPAL Initiate refund recovery: "paypal_recover_refund", refund after advance loan: "pre_loan_refund", recovery type: "recovery_refund", PAYPAL initiate refund: "paypal_issue_refund", guaranteed refund: "guarantee_pay_refund" |
| `target.child_order_list.send_goods_operator` | String | no | shipping type "SELLER_SEND_GOODS": shipped by seller; "WAREHOUSE_SEND_GOODS": shipped by warehouse |
| `target.child_order_list.sku_code` | String | no | sku code |
| `target.child_order_list.snapshot_id` | String | no | snapshot id |
| `target.child_order_list.snapshot_small_photo_path` | String | no | snapshot small photo path |
| `target.child_order_list.product_img_url` | String | no | product image url |
| `target.child_order_list.product_snap_url` | String | no | product snapshot url |
| `target.child_order_list.goods_prepare_time` | Number | no | goods prepare time |
| `target.child_order_list.logistics_service_name` | String | no | logistics service name |
| `target.child_order_list.buyer_memo` | String | no | buyer Notes (child order Level) |
| `target.child_order_list.logistics_warehouse_type` | String | no | logistics warehouse type |
| `target.child_order_list.tags` | String[] | no | various tag in child order |
| `target.child_order_list.already_taxed` | String | no | U_TAXED overseas warehouse tax, cross-border tax is I_TAXED |
| `target.child_order_list.extend_map` | String | no | Stores the extended parameters of sub-orders, in Json format orderBusinessModel: business model siteLang: order language |
| `target.seller_operator_aliidloginid` | String | no | seller operator ali login id |
| `target.seller_operator_login_id` | String | no | Seller operator login id |
| `target.seller_signer_fullname` | String | no | seller signer fullname |
| `target.settlement_currency` | String | no | payment amount settlement currency |
| `target.cod` | Boolean | no | whether it is a cash on delivery order |
| `target.new_order_amount` | Object | no | the new order amount is more accurate than order_amount, taking into account the seller's price adjustment and COD fees. Only limited to new orders (some orders created during 7.18-7.31 and all orders created after 8.1). |
| `target.new_order_amount.currency_code` | String | no | currency code |
| `target.new_order_amount.amount` | String | no | amount |
| `target.cancel_request_reason` | String | no | the reason why the buyer applied to cancel the order is only valid for the order being cancelled. |
| `target.seller_order_amount` | Object | no | the new order amount is more accurate than order_amount, taking into account the seller's price adjustment and COD fees. Only limited to new orders (some orders created during 7.18-7.31 and all orders created after 8.1). Orders with tax included price, excluding tax |
| `target.seller_order_amount.currency_code` | String | no | currency code |
| `target.seller_order_amount.amount` | String | no | amount |
| `target.escrow_fee` | Object | no | Handling fee (deprecated) |
| `target.escrow_fee.amount` | String | no | Amount |
| `target.escrow_fee.cent` | Number | no | smallest monetary unit |
| `target.escrow_fee.cent_factor` | Number | no | product factor to the smallest monetary unit |
| `target.escrow_fee.currency` | Object | no | currency |
| `target.escrow_fee.currency.currency_code` | String | no | currency code |
| `target.escrow_fee.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.escrow_fee.currency.display_name` | String | no | currency display name |
| `target.escrow_fee.currency.numeric_code` | Number | no | currency numeric code |
| `target.escrow_fee.currency.symbol` | String | no | currency symbol |
| `target.escrow_fee.currency_code` | String | no | currency code |
| `target.frozen_status` | String | no | frozen state |
| `target.fund_status` | String | no | fund status |
| `target.gmt_create` | String | no | order creation time (this time is US Pacific Time) |
| `target.gmt_modified` | String | no | order modification time (this time is US Pacific Time) |
| `target.gmt_pay_success` | String | no | payment success time (same meaning as the gmtPayTime field in the order list) (this time is US Pacific Time) |
| `target.gmt_trade_end` | String | no | order end time (this time is US Pacific Time) |
| `target.id` | Number | no | order id |
| `target.init_oder_amount` | Object | no | total product amount |
| `target.init_oder_amount.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.init_oder_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.init_oder_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.init_oder_amount.currency` | Object | no | currency |
| `target.init_oder_amount.currency.currency_code` | String | no | currency code |
| `target.init_oder_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.init_oder_amount.currency.display_name` | String | no | currency display name |
| `target.init_oder_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.init_oder_amount.currency.symbol` | String | no | currency symbol |
| `target.init_oder_amount.currency_code` | String | no | currency code |
| `target.issue_info` | Object | no | dispute information |
| `target.issue_info.issue_model` | String | no | dispute type |
| `target.issue_info.issue_status` | String | no | dispute status: processing, dispute cancellation canceled_issue, dispute completed, refund processing completed |
| `target.issue_info.issue_time` | String | no | dispute creation time (this time is American Pacific time) |
| `target.issue_status` | String | no | dispute status (IN_ISSUE: dispute in progress, NO_ISSUE: no dispute; END_ISSUE: dispute ended) |
| `target.loan_info` | Object | no | loan information |
| `target.loan_info.loan_amount` | Object | no | loan amount |
| `target.loan_info.loan_amount.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.loan_info.loan_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.loan_info.loan_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.loan_info.loan_amount.currency` | Object | no | currency description |
| `target.loan_info.loan_amount.currency.currency_code` | String | no | currency code |
| `target.loan_info.loan_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.loan_info.loan_amount.currency.display_name` | String | no | currency display name |
| `target.loan_info.loan_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.loan_info.loan_amount.currency.symbol` | String | no | currency symbol |
| `target.loan_info.loan_amount.currency_code` | String | no | currency code |
| `target.loan_info.loan_time` | String | no | loan time (this time is US Pacific Time) |
| `target.loan_status` | String | no | loan status ("loan_none": no loan; "wait_loan": waiting for loan; "loan_ok": loan successful) |
| `target.logisitcs_escrow_fee_rate` | String | no | Shipping commission ratio (deprecated) |
| `target.logistic_info_list` | Object[] | no | logistics information |
| `target.logistic_info_list.gmt_received` | String | no | delivery time (this time is US Pacific Time) |
| `target.logistic_info_list.gmt_send` | String | no | shipping time (this time is US Pacific Time) |
| `target.logistic_info_list.have_tracking_info` | Boolean | no | is it possible to obtain logistics tracking information |
| `target.logistic_info_list.logistics_no` | String | no | logistics tracking number |
| `target.logistic_info_list.logistics_service_name` | String | no | shipping logistics service display route name |
| `target.logistic_info_list.logistics_type_code` | String | no | logistics service name key (same as service_name in the delivery statement) |
| `target.logistic_info_list.receive_status` | String | no | delivery status. (default: initial value; received: has been successfully delivered; not_received: has not been properly delivered; suspected_received: is suspected of being delivered) |
| `target.logistic_info_list.recv_status_desc` | String | no | reason for non-delivery, such as country/region mismatch |
| `target.logistic_info_list.ship_order_id` | Number | no | logistics order ID |
| `target.logistics_amount` | Object | no | logistics costs |
| `target.logistics_amount.amount` | String | no | amount (mount=cent/cant_factor) |
| `target.logistics_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.logistics_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.logistics_amount.currency` | Object | no | currency |
| `target.logistics_amount.currency.currency_code` | String | no | currency code |
| `target.logistics_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.logistics_amount.currency.display_name` | String | no | currency display name |
| `target.logistics_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.logistics_amount.currency.symbol` | String | no | currency symbol |
| `target.logistics_amount.currency_code` | String | no | currency code |
| `target.logistics_status` | String | no | logistics status: NO_LOGISTICS No logistics information, waiting for the seller to ship WAIT_SELLER_SEND_GOODS, the seller has partially shipped SELLER_SEND_PART_GOODS, the seller has shipped SELLER_SEND_GOODS, the buyer has confirmed receipt BUYER_ACCEPT_GOODS,NO_LOGISTICS |
| `target.memo` | String | no | buyer notes (order level) |
| `target.opr_log_dto_list` | Object[] | no | operation log list |
| `target.opr_log_dto_list.action_type` | String | no | operation type, used to record operation events. Possible values are front_create_order, front_seller_send_all_goods, front_seller_send_part_goods, front_pay_online_success, front_trade_completed, front_trade_success, trade_close, front_buyerComfirmAcceptGoods, front_sellerAnnounceSendGoods, front_paypal_pay_success, front_pay_wu_success, front_pay_qw_success, front _mb_pay_success, cancel_order_close_trade, buyer_close_cancel, pledge_refund_ing, pledge_refund_fail, pledge_refund_success, pledge_issue_buyer_create, pledge_issue_buyer_modify, pledge_issue_buyer_accept, pledge_issue_buyer_cancel, pledge_issue_cs_cancel_money, risk_control_pass , buyer_cancle_group_after_payment, group_success, group_failure, buyer_cancle_group_after_payment, presell_promotion_end |
| `target.opr_log_dto_list.child_order_id` | Number | no | child order id |
| `target.opr_log_dto_list.gmt_create` | String | no | creation time (this time is US Pacific Time) |
| `target.opr_log_dto_list.gmt_modified` | String | no | modification time (this time is US Pacific Time) |
| `target.opr_log_dto_list.id` | Number | no | id |
| `target.opr_log_dto_list.memo` | String | no | operational notes |
| `target.opr_log_dto_list.operator` | String | no | operator |
| `target.opr_log_dto_list.order_id` | Number | no | order id |
| `target.order_amount` | Object | no | order amount |
| `target.order_amount.amount` | String | no | amount |
| `target.order_amount.cent` | Number | no | minimum currency unit (e.g. RMB: cents) |
| `target.order_amount.cent_factor` | Number | no | product factor to the smallest monetary unit (e.g. RMB: 100) |
| `target.order_amount.currency` | Object | no | currency |
| `target.order_amount.currency.currency_code` | String | no | currency code |
| `target.order_amount.currency.default_fraction_digits` | Number | no | default minimum precision |
| `target.order_amount.currency.display_name` | String | no | currency display name |
| `target.order_amount.currency.numeric_code` | Number | no | currency numeric code |
| `target.order_amount.currency.symbol` | String | no | currency symbol |
| `target.order_amount.currency_code` | String | no | currency code |
| `target.order_end_reason` | String | no | reason for order end |
| `target.order_msg_list` | Object[] | no | message (deprecated) |
| `target.order_msg_list.business_order_id` | Number | no | business order id |
| `target.order_msg_list.content` | String | no | message content |
| `target.order_msg_list.gmt_create` | String | no | creation time |
| `target.order_msg_list.gmt_modified` | String | no | modification time |
| `target.order_msg_list.id` | Number | no | id |
| `target.order_msg_list.poster` | String | no | information sender (buyer; seller) |
| `target.order_msg_list.receiver_admin_seq` | Number | no | recipient’s main account number |
| `target.order_msg_list.receiver_first_name` | String | no | receiver first name |
| `target.order_msg_list.receiver_last_name` | String | no | receiver last name |
| `target.order_msg_list.receiver_login_id` | String | no | receiver account ID |
| `target.order_msg_list.receiver_seq` | Number | no | receiver sequence number |
| `target.order_msg_list.sender_admin_seq` | Number | no | sender admin sequence number |
| `target.order_msg_list.sender_first_name` | String | no | sender first name |
| `target.order_msg_list.sender_last_name` | String | no | sender last name |
| `target.order_msg_list.sender_login_id` | String | no | sender login id |
| `target.order_msg_list.sender_seq` | Number | no | sender sequence number |
| `target.order_msg_list.status` | String | no | message status |
| `target.order_status` | String | no | order status |
| `target.over_time_left` | String | no | current status timeout date (this time is US Pacific Time) |
| `target.pay_amount_by_settlement_cur` | String | no | buyer payment amount (settlement currency) |
| `target.payment_type` | String | no | Payment method (migs credit card payment is through the RMB channel; migs102 MasterCard payment is through the RMB channel; migs101Visa payment is through the RMB channel; pp101 PayPal; mb MoneyBooker channel; tt101 Bank Transfer payment; wu101 West Union payment; wp101 Visa payment is through the US dollar channel; wp102 Mastercard uses the US dollar channel for payment; qw101 QIWI payment; cybs101 Visa uses the CYBS channel for payment; cybs102 Mastercard uses the CYBS channel for payment; wm101 WebMoney payment; ebanx101 Brazilian Beloto payment;) |
| `target.is_phone` | Boolean | no | Whether to place an order via mobile phone |
| `target.receipt_address` | Object | no | Shipping address information |
| `target.receipt_address.tAN` | String | no | district |
| `target.receipt_address.contact_email` | String | no | contact email |
| `target.receipt_address.address_type` | String | no | address type |
| `target.receipt_address.tax_number` | String | no | tax number |
| `target.receipt_address.local_address` | Object | no | local_address |
| `target.receipt_address.local_address.province` | String | no | local province |
| `target.receipt_address.local_address.city` | String | no | local city |
| `target.receipt_address.nat_addr` | String | no | ‌‌saudi arabia national address |
| `target.receipt_address.address` | String | no | address |
| `target.receipt_address.address2` | String | no | This field represents the house number; it is mandatory to collect and use it for fulfillment |
| `target.receipt_address.city` | String | no | city |
| `target.receipt_address.contact_person` | String | no | This field represents the only valid recipient name |
| `target.receipt_address.country` | String | no | country |
| `target.receipt_address.detail_address` | String | no | detail address |
| `target.receipt_address.fax_area` | String | no | fax area |
| `target.receipt_address.fax_country` | String | no | fax country |
| `target.receipt_address.fax_number` | String | no | fax number |
| `target.receipt_address.mobile_no` | String | no | mobile number |
| `target.receipt_address.phone_area` | String | no | phone area |
| `target.receipt_address.phone_country` | String | no | phone country |
| `target.receipt_address.phone_number` | String | no | phone number |
| `target.receipt_address.province` | String | no | province |
| `target.receipt_address.zip` | String | no | zip |
| `target.receipt_address.cpf_no` | String | no | brazilian personal tax number |
| `target.buyer_info` | Object | no | buyer information |
| `target.buyer_info.country` | String | no | country |
| `target.buyer_info.first_name` | String | no | first name |
| `target.buyer_info.last_name` | String | no | last name |
| `target.buyer_info.login_id` | String | no | login id |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.new.redefining.findorderbyid' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051570640' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'seller_channel_id=1234' \\
-d 'param1=%7B%22show_id%22%3A%221%22%2C%22need_local_address%22%3A%22false%22%2C%22ext_info_bit_flag%22%3A%22111111%22%2C%22field_list%22%3A%221%22%2C%22order_id%22%3A%2212345678%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.new.redefining.findorderbyid')
request.add_api_param('seller_channel_id', '1234')
request.add_api_param('param1', '{\\"show_id\\":\\"1\\",\\"need_local_address\\":\\"false\\",\\"ext_info_bit_flag\\":\\"111111\\",\\"field_list\\":\\"1\\",\\"order_id\\":\\"12345678\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "time_stamp": "2018-04-09 19:31:59",
 "request_id": "0ba2887315178178017221014",
 "target": {
 "gmt_create": "2018-03-01 12:12",
 "adjust_fee": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "frozen_status": "NO_FROZEN",
 "memo": "Please send white one",
 "seller_operator_aliidloginid": "1234",
 "logistics_status": "BUYER_ACCEPT_GOODS",
 "order_status": "FINISH",
 "include_tax_fee": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "seller_order_amount": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "order_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "1",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "semi_switch_ship_deadline": "n/a",
 "id": "123456",
 "logistic_info_list": [
 {
 "gmt_received": "2018-03-01 12:12",
 "logistics_service_name": "ePacket",
 "ship_order_id": "1564676766",
 "recv_status_desc": "国家/地区不匹配",
 "logistics_no": "w1234567890",
 "have_tracking_info": "false",
 "gmt_send": "2018-03-01 12:12",
 "logistics_type_code": "EMS_ZX_ZX_US",
 "receive_status": "default"
 }
 ],
 "is_phone": "true",
 "buyer_info": {
 "country": "US",
 "login_id": "us100001",
 "last_name": "Wilson",
 "first_name": "John"
 },
 "payment_amount": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "opr_log_dto_list": [
 {
 "child_order_id": "5654645645",
 "gmt_create": "2018-03-01 12:12",
 "action_type": "front_seller_send_all_goods",
 "memo": "create order",
 "id": "237902849935804",
 "gmt_modified": "2018-03-01 12:12",
 "order_id": "565646546",
 "operator": "cn1234"
 }
 ],
 "buyer_signer_fullname": "John Wilson",
 "settlement_currency": "USD",
 "payment_type": "migs",
 "cancel_request_reason": "sellerDidnotuseBuyerLogisticType",
 "logisitcs_escrow_fee_rate": "0.00",
 "pay_amount_by_settlement_cur": "1.01",
 "semi_ship_estimated_revenue": "n/a",
 "loan_info": {
 "loan_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "1",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "loan_time": "2018-03-01 12:12"
 },
 "gmt_modified": "2018-03-01 12:12",
 "promotion_fee": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "order_msg_list": [
 {
 "gmt_create": "2018-03-01 12:12",
 "business_order_id": "123456",
 "receiver_seq": "12345",
 "gmt_modified": "2018-03-01 12:12",
 "receiver_admin_seq": "1455",
 "content": "Please send the goods asap",
 "sender_seq": "12345",
 "receiver_login_id": "cn12345",
 "sender_admin_seq": "12345",
 "sender_last_name": "Davis",
 "receiver_last_name": "Wilson",
 "id": "1",
 "sender_first_name": "Adam",
 "sender_login_id": "cn12345",
 "poster": "buyer",
 "receiver_first_name": "John",
 "status": "1"
 }
 ],
 "issue_info": {
 "issue_status": "ACCEPTISSUE",
 "issue_model": "ORDINARY_ISSUE",
 "issue_time": "2018-03-01 12:12"
 },
 "buyerloginid": "us100001",
 "new_order_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "oaid": "12csad23123",
 "original_template_setting_fee": "n/a",
 "loan_status": "loan_ok",
 "receipt_address": {
 "tAN": "Aguaje de la Cabana",
 "zip": "612345",
 "country": "US",
 "address": "1",
 "address_type": "COLLECTION_POINT/HOME 自提/宅配",
 "address2": "1",
 "city": "Ulan-ude",
 "contact_person": "Mark Tugarinov",
 "detail_address": "Zelenograd korpus 133 kvartira 323",
 "mobile_no": "12345678",
 "fax_number": "67890",
 "fax_area": "12345678",
 "cpf_no": "58264675417",
 "contact_email": "666@qq.com",
 "province": "Republic of Buryatia",
 "tax_number": "12345678",
 "nat_addr": "ABCD1234",
 "local_address": {
 "province": "本地省份",
 "city": "本地城市"
 },
 "phone_country": "+86",
 "fax_country": "04",
 "phone_number": "1",
 "phone_area": "+07"
 },
 "actual_fee": {
 "amount": "1.23",
 "currency_code": "USD"
 },
 "fund_status": "PAY_SUCCESS",
 "over_time_left": "2018-03-01 12:12",
 "refund_info": {
 "refund_coupon_amt": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "refund_status": "refund_ok",
 "refund_type": "sale_refun",
 "refund_time": "2018-03-01 12:12",
 "refund_cash_amt": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "amount_str": "0.01",
 "currency_code": "USD"
 },
 "refund_reason": "no reason"
 },
 "issue_status": "IN_ISSUE",
 "child_order_list": [
 {
 "lot_num": "12",
 "loan_info": {
 "loan_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "amount_str": "0.01",
 "currency_code": "USD"
 },
 "loan_time": "2016-12-12 12:12"
 },
 "snapshot_id": "123456",
 "product_count": "1",
 "child_issue_info": {
 "issue_status": "processing",
 "issue_model": "ORDINARY_ISSUE",
 "issue_time": "2016-12-12 12:12"
 },
 "frozen_status": "NO_FROZEN",
 "product_price": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "child_order_id": "3456789045",
 "order_status": "FINISH",
 "snapshot_small_photo_path": "http://ae01.alicdn.com/kf/HLB1fbd5ce3t0.jpg",
 "product_snap_url": "//www.aliexpress.com/snapshot/null.html?orderId\=12345",
 "product_id": "1234567",
 "init_order_amt": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "id": "45667889",
 "buyer_memo": "Please change the price",
 "logistics_type": "EMS_ZX_ZX_US",
 "product_img_url": "HLB1fbd5ce3t0.jpg",
 "logistics_service_name": "EMS",
 "goods_prepare_time": "3",
 "afflicate_fee_rate": "0",
 "fund_status": "PAY_SUCCESS",
 "product_attributes": "{\\\\\\"sku\\\\\\":[]}",
 "product_standard": "n/a",
 "refund_info": {
 "refund_coupon_amt": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "amount_str": "0.01",
 "currency_code": "USD"
 },
 "refund_status": "refund_frozen",
 "refund_type": "payout_refund",
 "refund_time": "2018-03-01 12:12",
 "refund_cash_amt": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "amount_str": "0.01",
 "currency_code": "USD"
 },
 "refund_reason": "no reason"
 },
 "already_taxed": "U_TAXED",
 "issue_status": "IN_ISSUE",
 "product_name": "AXE Phone",
 "product_unit": "piece",
 "logistics_warehouse_type": "cainiaoInternationalWarehouse",
 "tags": [],
 "escrow_fee_rate": "0.08",
 "send_goods_operator": "SELLER_SEND_GOODS",
 "logistics_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "amount_str": "0.01",
 "currency_code": "USD"
 },
 "extend_map": "{ \\"hscode\\": 12345678,\\"orderBusinessModel\\":\\"SEMI_CHOICE_SELF\\",\\"siteLang\\":\\"es_ES\\"}",
 "order_sort_id": "1",
 "sku_code": "4038489019042"
 }
 ],
 "gmt_trade_end": "2018-03-01 12:12",
 "init_oder_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "retail_sales_tax": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "new_seller_order_amount": {
 "amount": "1.33",
 "currency_code": "USD"
 },
 "seller_operator_login_id": "cn1234",
 "order_end_reason": "1",
 "self_ship_estimated_revenue": "n/a",
 "logistics_amount": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "extend_map": "{\\"s_s\\":\\"1\\"}",
 "cod": "true",
 "escrow_fee": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "gmt_pay_success": "2018-03-01 12:12",
 "child_order_ext_info_list": [
 {
 "quantity": "1",
 "category_id": "12345",
 "product_id": "3456789",
 "sku_id": "3456789",
 "sku": "{\\\\\\"sku\\\\\\":[{\\\\\\"skuImg\\\\\\":\\\\\\"\\\\\\",\\\\\\"selfDefineValue\\\\\\":\\\\\\"1\\\\\\",\\\\\\"pName\\\\\\":\\\\\\"Color\\\\\\",\\\\\\"pValueId\\\\\\":29,\\\\\\"pValue\\\\\\":\\\\\\"White\\\\\\",\\\\\\"showType\\\\\\":\\\\\\"colour_atla\\\\\\",\\\\\\"pId\\\\\\":14,\\\\\\"order\\\\\\":1},{\\\\\\"skuImg\\\\\\":\\\\\\"\\\\\\",\\\\\\"selfDefineValue\\\\\\":\\\\\\"\\\\\\",\\\\\\"pName\\\\\\":\\\\\\"Size\\\\\\",\\\\\\"pValueId\\\\\\":100014064,\\\\\\"pValue\\\\\\":\\\\\\"S\\\\\\",\\\\\\"showType\\\\\\":\\\\\\"none\\\\\\",\\\\\\"pId\\\\\\":5,\\\\\\"order\\\\\\":3}]}",
 "unit_price": {
 "amount": "0.01",
 "cent": "1",
 "cent_factor": "100",
 "currency": {
 "symbol": "$",
 "numeric_code": "840",
 "default_fraction_digits": "2",
 "display_name": "US Dollar",
 "currency_code": "USD"
 },
 "currency_code": "USD"
 },
 "product_name": "AXE Phone"
 }
 ],
 "seller_signer_fullname": "Frank Li"
 }
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `40031` | This seller account does not have permission to access this kind of order | The current type of order does not support querying. At present, this interface only supports querying 1. POP (including semi custodial), 2. Overseas custodial type transaction order information |
| `isp.50001` | query order fail | query order fail, please try again |
| `40108` | The channel seller id does not match the seller | The channel seller id does not match the seller, please use API:global.seller.relation.query to get the correct channel seller id |
| `40032` | Error occurred while querying order with this order id | Order query failed, the reasons may be as follows, please check yourself:1. The order_id in the query parameter is not the correct order_id. Please check the request yourself to ensure the authenticity and accuracy of the query order number;2. This interface only supports querying main orders. Please check the request yourself to ensure that the query order number is the main order number used;3. This interface only supports querying order information under the merchant's own store. Please check the request with confidence to ensure consistency between the token called by the interface and the merchant to which the order belongs;4. At present, there is no open interface capability for fully managed trading orders, and this interface does not support querying fully managed trading orders. Please check the order_id queried by yourself, as it cannot be a fully managed trading order. |
