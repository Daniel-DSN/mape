# Order list query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 499

## Overview

Query the order list. If you want to use modify as a query criterion, you need to add createdate to control the query scope. Searchable time range; The default is 180 days, 30 days for querying closed orders.


- **Last modified**: 2022-03-30 10:35:57
- **Views**: 37366
- **Auth type**: 1
- **Path**: `aliexpress.trade.seller.orderlist.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param_aeop_order_query` | Object | no | Detailed reference is as follows |
| `param_aeop_order_query.seller_channel_id` | Number | no | Seller Channel Id |
| `param_aeop_order_query.code` | String | no | code |
| `param_aeop_order_query.biz_type` | String | no | business code |
| `param_aeop_order_query.buyer_login_id` | String | no | Buyer login id |
| `param_aeop_order_query.create_date_end` | String | no | The end value of the order creation time, format: yyyy-mm-dd hh:mm:ss, this time is the US Pacific Time |
| `param_aeop_order_query.create_date_start` | String | no | The starting value of order creation time, format is: yyyy-mm-dd hh:mm:ss. This time is the US Pacific Time |
| `param_aeop_order_query.current_page` | Number | yes | page number |
| `param_aeop_order_query.modified_date_end` | String | no | The end time of order modification value, format: yyyy-mm-dd hh:mm:ss. This time is the US Pacific Time |
| `param_aeop_order_query.modified_date_start` | String | no | The start time of order modification value, format: yyyy-mm-dd hh:mm:ss. This time is the US Pacific Time |
| `param_aeop_order_query.order_status` | String | no | Order status: PLACE_ORDER_SUCCESS: Waiting for buyer's payment; IN_CANCEL: Buyer applies for cancellation; WAIT_SELLER_SEND_GOODS: Waiting for you to ship; SELLER_PART_SEND_GOODS: Partial shipment; WAIT_BUYER_ACCEPT_GOODS: Waiting for buyer to receive the goods; FUND_PROCESSING: Buyer and seller reach an agreement, funds are being processed; IN_ISSUE: Orders in dispute; IN_FROZEN: Frozen orders; WAIT_SELLER_EXAMINE_MONEY: Waiting for you to confirm the amount; RISK_CONTROL: The order is under risk control for 24 hours, starting from the time the buyer completes the online payment and lasting for 24 hours. The above status inquiries can be queried separately. If the order status query is not sent, the order information does not include (FINISH, the order status has been completed) FINISH: The order has been completed and needs to be queried separately. |
| `param_aeop_order_query.order_status_list` | String[] | no | Query order information under multiple order statuses. For specific order statuses, see order_status description |
| `param_aeop_order_query.page_size` | Number | yes | Number of entries per page |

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
| `result` | Object | no | Response details |
| `result.current_page` | Number | no | Current page number |
| `result.error_code` | String | no | Error Code |
| `result.error_message` | String | no | Error Message |
| `result.page_size` | Number | no | Number of entries per page |
| `result.success` | Boolean | no | Success |
| `result.target_list` | Object[] | no | The output parameters are as follows |
| `result.target_list.extend_map` | String | no | The extended parameters for storing main-orders are a map serialized into Json.  |
| `result.target_list.biz_type` | String | no | Order type. (AE_COMMON: common order; AE_TRIAL: trial order; AE_RECHARGE: mobile phone recharge order) |
| `result.target_list.buyer_login_id` | String | no | Buyer login id |
| `result.target_list.buyer_signer_fullname` | String | no | Buyer's full name |
| `result.target_list.end_reason` | String | no | End reason |
| `result.target_list.escrow_fee` | Object | no | Fees |
| `result.target_list.escrow_fee.amount` | String | no | Amount |
| `result.target_list.escrow_fee.currency_code` | String | no | Currency |
| `result.target_list.escrow_fee_rate` | Number | no | Fee Rate |
| `result.target_list.frozen_status` | String | no | Freeze status. (NO_FROZEN: not frozen; IN_FROZEN: frozen) |
| `result.target_list.fund_status` | String | no | Fund status. (NOT_PAY: not paid; PAY_SUCCESS: payment successful; WAIT_SELLER_CHECK: seller checks the payment) |
| `result.target_list.gmt_create` | String | no | Order creation time |
| `result.target_list.gmt_pay_time` | String | no | Order payment time (same meaning as the gmtPaysuccess field in order details.) |
| `result.target_list.gmt_send_goods_time` | String | no | Last order delivery time (no return time for completed orders) |
| `result.target_list.gmt_update` | String | no | Order last updated time |
| `result.target_list.has_request_loan` | Boolean | no | Have you requested a loan |
| `result.target_list.issue_status` | String | no | Dispute status. (NO_ISSUE: no dispute; IN_ISSUE: in dispute; END_ISSUE: dispute ended) |
| `result.target_list.left_send_good_day` | String | no | Remaining delivery time (days) |
| `result.target_list.left_send_good_hour` | String | no | Remaining delivery time (hours) |
| `result.target_list.left_send_good_min` | String | no | Remaining delivery time (minutes) |
| `result.target_list.loan_amount` | Object | no | Loan Amount |
| `result.target_list.loan_amount.amount` | String | no | Amount |
| `result.target_list.loan_amount.currency_code` | String | no | Currency |
| `result.target_list.logisitcs_escrow_fee_rate` | String | no | Freight Commission Rate |
| `result.target_list.logistics_status` | String | no | Logistics status. (WAIT_SELLER_SEND_GOODS: Waiting for the seller to ship; SELLER_SEND_PART_GOODS: The seller has shipped part of the goods; SELLER_SEND_GOODS: The seller has shipped; BUYER_ACCEPT_GOODS: The buyer has confirmed receipt; NO_LOGISTICS: No logistics flow information) |
| `result.target_list.order_detail_url` | String | no | Order details link |
| `result.target_list.order_id` | Number | no | Order ID |
| `result.target_list.order_status` | String | no | Order Status |
| `result.target_list.pay_amount` | Object | no | Payment Amount |
| `result.target_list.pay_amount.amount` | String | no | Amount |
| `result.target_list.pay_amount.currency_code` | String | no | Currency |
| `result.target_list.payment_type` | String | no | Payment method. (migs: credit card payment in RMB; migs102: MasterCard payment and RMB payment; migs101: Visa payment and RMB payment; pp101: PayPal; mb: MoneyBooker channel; tt101: Bank Transfer payment; wu101: West Union payment; wp101: Visa payment in USD; wp102: Mastercard payment in USD; qw101: QIWI payment; cybs101: Visa payment in CYBS channel; cybs102: Mastercard payment in CYBS channel; wm101: WebMoney payment; ebanx101: Brazil Beloto payment) |
| `result.target_list.phone` | Boolean | no | Is it a mobile order? |
| `result.target_list.product_list` | Object[] | no | Product List |
| `result.target_list.product_list.extend_map` | String | no | The extended parameters for storing sub-orders are a map serialized into Json. "orderBusinessModel":"SEMI_CHOICE_SELF" is semi-managed |
| `result.target_list.product_list.afflicate_fee_rate` | String | no | Affiliate Commission Rate |
| `result.target_list.product_list.buyer_signer_first_name` | String | no | Buyer firstName |
| `result.target_list.product_list.buyer_signer_last_name` | String | no | Buyer lastName |
| `result.target_list.product_list.can_submit_issue` | Boolean | no | Can a sub-order be submitted for dispute? |
| `result.target_list.product_list.child_id` | Number | no | Sub-order id |
| `result.target_list.product_list.delivery_time` | String | no | Delivery time |
| `result.target_list.product_list.escrow_fee_rate` | String | no | Trading commission ratio |
| `result.target_list.product_list.freight_commit_day` | String | no | Time limit |
| `result.target_list.product_list.fund_status` | String | no | Fund status. (NOT_PAY: not paid; PAY_SUCCESS: payment successful; WAIT_SELLER_CHECK: seller checks the payment) |
| `result.target_list.product_list.goods_prepare_time` | Number | no | Stocking time |
| `result.target_list.product_list.issue_mode` | String | no | Type of dispute |
| `result.target_list.product_list.issue_status` | String | no | Dispute status. (NO_ISSUE: no dispute; IN_ISSUE: in dispute; END_ISSUE: dispute ended) |
| `result.target_list.product_list.logistics_amount` | Object | no | Logistics costs (there is no shipping cost for sub-orders, please ignore it) |
| `result.target_list.product_list.logistics_amount.amount` | String | no | Amount |
| `result.target_list.product_list.logistics_amount.currency_code` | String | no | Currency |
| `result.target_list.product_list.logistics_service_name` | String | no | Logistics Services |
| `result.target_list.product_list.logistics_type` | String | no | Logistics Type |
| `result.target_list.product_list.memo` | String | no | Buyer's Notes |
| `result.target_list.product_list.money_back3x` | Boolean | no | Is it a fake product that pays three times the price? |
| `result.target_list.product_list.order_id` | Number | no | Order ID |
| `result.target_list.product_list.product_count` | Number | no | Quantity of products |
| `result.target_list.product_list.product_id` | Number | no | Product ID |
| `result.target_list.product_list.product_img_url` | String | no | Product main image URL |
| `result.target_list.product_list.product_name` | String | no | Product Name |
| `result.target_list.product_list.product_snap_url` | String | no | Snapshot URL |
| `result.target_list.product_list.product_standard` | String | no | Product Specifications |
| `result.target_list.product_list.product_unit` | String | no | Commodity Unit |
| `result.target_list.product_list.product_unit_price` | Object | no | Unit price |
| `result.target_list.product_list.product_unit_price.amount` | String | no | Amount |
| `result.target_list.product_list.product_unit_price.currency_code` | String | no | Currency |
| `result.target_list.product_list.send_goods_operator` | String | no | Shipper type. "SELLER_SEND_GOODS": shipped by seller; "WAREHOUSE_SEND_GOODS": shipped by warehouse |
| `result.target_list.product_list.send_goods_time` | String | no | Last delivery time |
| `result.target_list.product_list.show_status` | String | no | Order display status |
| `result.target_list.product_list.sku_code` | String | no | Product Code |
| `result.target_list.product_list.son_order_status` | String | no | Sub-order status |
| `result.target_list.product_list.total_product_amount` | Object | no | Total product amount |
| `result.target_list.product_list.total_product_amount.amount` | String | no | Amount |
| `result.target_list.product_list.total_product_amount.currency_code` | String | no | Currency |
| `result.target_list.product_list.tags` | String[] | no | tags in sub-orders |
| `result.target_list.seller_login_id` | String | no | Seller Login ID |
| `result.target_list.seller_operator_login_id` | String | no | The login ID of the seller operator |
| `result.target_list.seller_signer_fullname` | String | no | Seller's Full Name |
| `result.target_list.timeout_left_time` | Number | no | The remaining time of the timeout in the current state (negative number indicates the time has expired) |
| `result.time_stamp` | String | no | timeStamp |
| `result.total_count` | Number | no | Total quantity (SC orders are not included in the results) |
| `result.total_page` | Number | no | Total pages |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.seller.orderlist.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051570436' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param_aeop_order_query=%7B%22modified_date_start%22%3A%222017-10-12+12%3A12%3A12%22%2C%22modified_date_end%22%3A%222017-10-12+12%3A12%3A12%22%2C%22order_status%22%3A%22SELLER_PART_SEND_GOODS%22%2C%22create_date_end%22%3A%222017-10-12+12%3A12%3A12%22%2C%22create_date_start%22%3A%222017-10-12+12%3A12%3A12%22%2C%22code%22%3A%221W2Q3S%22%2C%22seller_channel_id%22%3A%221234%22%2C%22biz_type%22%3A%22mart%22%2C%22buyer_login_id%22%3A%22test%22%2C%22current_page%22%3A%221%22%2C%22order_status_list%22%3A%5B%22SELLER_PART_SEND_GOODS%22%2C%22SELLER_PART_SEND_GOODS%22%5D%2C%22page_size%22%3A%2220%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.seller.orderlist.get')
request.add_api_param('param_aeop_order_query', '{\\"modified_date_start\\":\\"2017-10-12 12:12:12\\",\\"modified_date_end\\":\\"2017-10-12 12:12:12\\",\\"order_status\\":\\"SELLER_PART_SEND_GOODS\\",\\"create_date_end\\":\\"2017-10-12 12:12:12\\",\\"create_date_start\\":\\"2017-10-12 12:12:12\\",\\"code\\":\\"1W2Q3S\\",\\"seller_channel_id\\":\\"1234\\",\\"biz_type\\":\\"mart\\",\\"buyer_login_id\\":\\"test\\",\\"current_page\\":\\"1\\",\\"order_status_list\\":[\\"SELLER_PART_SEND_GOODS\\",\\"SELLER_PART_SEND_GOODS\\"],\\"page_size\\":\\"20\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "1",
 "target_list": [
 {
 "gmt_create": "2017-10-12 12:12:12",
 "left_send_good_day": "1",
 "frozen_status": "IN_FROZEN",
 "logistics_status": "NO_LOGISTICS",
 "order_detail_url": "http",
 "order_status": "PLACE_ORDER_SUCCESS",
 "left_send_good_min": "100",
 "left_send_good_hour": "1",
 "timeout_left_time": "120340569",
 "buyer_login_id": "test",
 "product_list": [
 {
 "buyer_signer_last_name": "1",
 "product_count": "1",
 "memo": "1",
 "freight_commit_day": "27",
 "delivery_time": "5-10",
 "issue_mode": "w",
 "can_submit_issue": "false",
 "money_back3x": "false",
 "product_snap_url": "http://www.aliexpress.com:1080/snapshot/null.html?orderId\\\=1160045860056286",
 "product_id": "2356980",
 "total_product_amount": {
 "amount": "1",
 "currency_code": "USD"
 },
 "logistics_type": "EMS",
 "show_status": "PLACE_ORDER_SUCCESS",
 "product_img_url": "http://g03.a.alicdn.com/kf/images/eng/no_photo.gif",
 "logistics_service_name": "EMS",
 "goods_prepare_time": "3",
 "afflicate_fee_rate": "0.03",
 "fund_status": "WAIT_SELLER_CHECK",
 "product_standard": "1111",
 "issue_status": "END_ISSUE",
 "product_unit_price": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "product_name": "mobile",
 "product_unit": "piece",
 "buyer_signer_first_name": "1",
 "tags": [],
 "escrow_fee_rate": "0.01",
 "child_id": "23457890",
 "send_goods_time": "2017-10-12 12:12:12",
 "send_goods_operator": "WAREHOUSE_SEND_GOODS",
 "son_order_status": "PLACE_ORDER_SUCCESS",
 "logistics_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "extend_map": "{\\"orderBusinessModel\\":\\"SEMI_CHOICE_SELF\\"}",
 "order_id": "222222",
 "sku_code": "12"
 }
 ],
 "seller_login_id": "cn1234",
 "gmt_send_goods_time": "2017-10-12 12:12:12",
 "end_reason": "buyer_confirm_goods",
 "gmt_pay_time": "2017-10-12 12:12:12",
 "fund_status": "WAIT_SELLER_CHECK",
 "biz_type": "AE_RECHARGE",
 "pay_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "issue_status": "END_ISSUE",
 "loan_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "buyer_signer_fullname": "test",
 "escrow_fee_rate": "1",
 "gmt_update": "2017-10-12 12:12:12",
 "payment_type": "ebanx101",
 "has_request_loan": "false",
 "seller_operator_login_id": "cn1234",
 "phone": "false",
 "extend_map": "{\\"remark\\", \\"商家订单备注\\"}",
 "escrow_fee": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "logisitcs_escrow_fee_rate": "1",
 "order_id": "1160045860056286",
 "seller_signer_fullname": "cn1234"
 }
 ],
 "time_stamp": "1",
 "success": "true",
 "total_count": "1",
 "total_page": "1",
 "error_code": "1",
 "current_page": "1",
 "page_size": "1"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `40108` | The channel seller id does not match the seller | The channel seller id does not match the seller, please use API:global.seller.relation.query to get the correct channel seller id |
| `10002` | Login id is empty/null | Please check if the authorization seller actually exists |
| `isp.50001` | query order fail | query order fail, please try again |
| `40104` | Illegal timestap format | Illegal timestap format |
| `40106` | dateRange cant be null | dateRange cant be null |
