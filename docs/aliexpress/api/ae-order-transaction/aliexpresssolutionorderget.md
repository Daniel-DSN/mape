# Get order list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 758

## Overview

Get Order List from AliExpress

- **Last modified**: 2022-04-12 10:40:02
- **Views**: 19131
- **Auth type**: 1
- **Path**: `aliexpress.solution.order.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `create_date_end` | String | no | create-end date. It should be set to Pacific Standard Time. Format: yyyy-MM-dd HH:mm:ss. The interval between the create_date_start and the create_date_end cannot exceed 180 days. The time interval for inquiring about a FINISH order cannot exceed 30 days. |
| `create_date_start` | String | no | create-start date. It should be set to Pacific Standard Time. The create_date_start and modified_date_start cannot be both empty. Format: yyyy-MM-dd HH:mm:ss. The interval between the create_date_start and the create_date_end cannot exceed 180 days. The time interval for inquiring about a FINISH order cannot exceed 30 days. |
| `modified_date_start` | String | no | modified-start date. It should be set to Pacific Standard Time. The create_date_start and modified_date_start cannot be both empty. Format: yyyy-MM-dd HH:mm:ss  |
| `order_status_list` | String[] | no | Query order information in multiple order status. For specific order status, see order_status description. |
| `buyer_login_id` | String | no | buyer login id |
| `page_size` | Number | yes | Number of pages per page |
| `modified_date_end` | String | no | modified-end date. It should be set to Pacific Standard Time. Format: yyyy-MM-dd HH:mm:ss  |
| `current_page` | Number | yes | the current page |
| `order_status` | String | no | Order status: PLACE_ORDER_SUCCESS: Waiting for buyer to pay; IN_CANCEL: Buyer request cancellation; WAIT_SELLER_SEND_GOODS: Waiting for your shipment; SELLER_PART_SEND_GOODS: Partial delivery; WAIT_BUYER_ACCEPT_GOODS: Waiting for buyer to receive goods; FUND_PROCESSING: Buyers agree, funds processing; IN_ISSUE : Orders in disputes; IN_FROZEN: Orders in freeze; WAIT_SELLER_EXAMINE_MONEY: Waiting for your confirmation amount; RISK_CONTROL: Orders are in 24 hours of risk control, starting 24 hours after the buyer's online payment is completed. The above status query can be separately queried separately, and the order status information is not included in the order status. (FINISH, closed order status) FINISH: The completed order needs to be queried separately. |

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
| `result` | Object | no | result |
| `result.error_message` | String | no | error massage |
| `result.total_count` | Number | no | total count(SC order is not include the result） |
| `result.target_list` | Object[] | no | target list |
| `result.target_list.timeout_left_time` | Number | no | The remain time of the current status (negative number indicates the timeout period) |
| `result.target_list.seller_signer_fullname` | String | no | seller fuller name |
| `result.target_list.seller_operator_login_id` | String | no | seller operator login id |
| `result.target_list.seller_login_id` | String | no | seller login id |
| `result.target_list.product_list` | Object[] | no | product list |
| `result.target_list.product_list.total_product_amount` | Object | no | total product amount |
| `result.target_list.product_list.total_product_amount.currency_code` | String | no | currency code |
| `result.target_list.product_list.total_product_amount.amount` | String | no | amount |
| `result.target_list.product_list.son_order_status` | String | no | child order status |
| `result.target_list.product_list.sku_code` | String | no | sku code |
| `result.target_list.product_list.show_status` | String | no | order show status |
| `result.target_list.product_list.send_goods_time` | String | no | Last delivery time |
| `result.target_list.product_list.send_goods_operator` | String | no | Shipper type. "SELLER_SEND_GOODS": seller shipping; "WAREHOUSE_SEND_GOODS": warehouse delivery |
| `result.target_list.product_list.product_unit_price` | Object | no | product unit price |
| `result.target_list.product_list.product_unit_price.currency_code` | String | no | currency code |
| `result.target_list.product_list.product_unit_price.amount` | String | no | amount |
| `result.target_list.product_list.product_unit` | String | no | product unit |
| `result.target_list.product_list.product_standard` | String | no | product standard |
| `result.target_list.product_list.product_snap_url` | String | no | product snap Url |
| `result.target_list.product_list.product_name` | String | no | product name |
| `result.target_list.product_list.product_img_url` | String | no | product main image url |
| `result.target_list.product_list.product_id` | Number | no | product id |
| `result.target_list.product_list.product_count` | Number | no | product count |
| `result.target_list.product_list.order_id` | Number | no | order ID |
| `result.target_list.product_list.money_back3x` | Boolean | no | fake one compensate three flag |
| `result.target_list.product_list.memo` | String | no | buyer memo |
| `result.target_list.product_list.logistics_type` | String | no | logistics service name( key) |
| `result.target_list.product_list.logistics_service_name` | String | no | logistics service show name |
| `result.target_list.product_list.logistics_amount` | Object | no | Logistics amount(sub-orders have no shipping costs, please ignore) |
| `result.target_list.product_list.logistics_amount.currency_code` | String | no | currency code |
| `result.target_list.product_list.logistics_amount.amount` | String | no | amount |
| `result.target_list.product_list.issue_status` | String | no | issue status (NO_ISSUE; IN_ISSUE; END_ISSUE) |
| `result.target_list.product_list.issue_mode` | String | no | issue mode |
| `result.target_list.product_list.goods_prepare_time` | Number | no | goods prepare days |
| `result.target_list.product_list.fund_status` | String | no | fund status (NOT_PAY; PAY_SUCCESS; WAIT_SELLER_CHECK) |
| `result.target_list.product_list.freight_commit_day` | String | no | Limited time |
| `result.target_list.product_list.escrow_fee_rate` | String | no | escrow fee rate |
| `result.target_list.product_list.delivery_time` | String | no | delivery time |
| `result.target_list.product_list.child_id` | Number | no | child order id |
| `result.target_list.product_list.can_submit_issue` | Boolean | no | Whether child orders can submit disputes |
| `result.target_list.product_list.buyer_signer_last_name` | String | no | buyer last name |
| `result.target_list.product_list.buyer_signer_first_name` | String | no | buyer first name |
| `result.target_list.product_list.afflicate_fee_rate` | String | no | afflicate fee rate |
| `result.target_list.phone` | Boolean | no | Whether mobile phone orders |
| `result.target_list.payment_type` | String | no | pay type: migs: Credit card payments go through the RMB channel; migs: 102MasterCard pays and takes the RMB channel; migs101:Visa Pay and take the RMB channel; pp101: PayPal; mb: MoneyBooker channel; tt101: Bank Transfer payment; wu101: West Union payment; wp101: Visa pays for the US dollar channel; wp102: Mastercard to pay for the US dollar channel; qw101: QIWI payment; cybs101: Visa takes the payment of the CYBS channel; cybs102: Mastercard to pay for CYBS channels; wm101: WebMoney payment; ebanx101: Brazilian Beloto payment; |
| `result.target_list.pay_amount` | Object | no | pay amount |
| `result.target_list.pay_amount.currency_code` | String | no | currency code |
| `result.target_list.pay_amount.amount` | String | no | amount |
| `result.target_list.order_status` | String | no | order status |
| `result.target_list.order_id` | Number | no | order ID |
| `result.target_list.order_detail_url` | String | no | order detail url |
| `result.target_list.logistics_status` | String | no | logistics status。logistics status。(WAIT_SELLER_SEND_GOODS: Waiting for seller to ship; SELLER_SEND_PART_GOODS: Partial delivery by seller; SELLER_SEND_GOODS: Seller has shipped; BUYER_ACCEPT_GOODS: Buyer has confirmed receipt; NO_LOGISTICS: No logistics transfer) |
| `result.target_list.logisitcs_escrow_fee_rate` | String | no | logistics escrow fee rate |
| `result.target_list.loan_amount` | Object | no | loan amount details |
| `result.target_list.loan_amount.currency_code` | String | no | currency code |
| `result.target_list.loan_amount.amount` | String | no | amount |
| `result.target_list.left_send_good_min` | String | no | Remaining delivery time (minute) |
| `result.target_list.left_send_good_hour` | String | no | Remaining delivery time (hour） |
| `result.target_list.left_send_good_day` | String | no | Remaining delivery time (days) |
| `result.target_list.issue_status` | String | no | issue status (NO_ISSUE; IN_ISSUE; END_ISSUE) |
| `result.target_list.has_request_loan` | Boolean | no | Have you requested a loan? |
| `result.target_list.gmt_update` | String | no | Last order update time |
| `result.target_list.gmt_send_goods_time` | String | no | Last order delivery time |
| `result.target_list.gmt_pay_time` | String | no | order pay time (The gmtPaysuccess field has the same meaning in the order details.)it's US Pacific time |
| `result.target_list.gmt_create` | String | no | order create time,it's US Pacific time |
| `result.target_list.fund_status` | String | no | fund status (NOT_PAY; PAY_SUCCESS; WAIT_SELLER_CHECK) |
| `result.target_list.frozen_status` | String | no | frozen status。(NO_FROZEN:no frozen; IN_FROZEN:in frozen) |
| `result.target_list.escrow_fee_rate` | Number | no | escrow fee rate |
| `result.target_list.escrow_fee` | Object | no | escrow fee |
| `result.target_list.escrow_fee.currency_code` | String | no | currency code |
| `result.target_list.escrow_fee.amount` | String | no | amount |
| `result.target_list.end_reason` | String | no | order finished reason |
| `result.target_list.buyer_signer_fullname` | String | no | buyer full name |
| `result.target_list.buyer_login_id` | String | no | buyer login id |
| `result.target_list.biz_type` | String | no | order type。（AE_COMMON:common type,AE_TRIAL:trial type;AE_RECHARGE:recharge order) |
| `result.target_list.offline_pickup_type` | String | no | pickup type of order |
| `result.page_size` | Number | no | the number of each page |
| `result.error_code` | String | no | error code |
| `result.current_page` | Number | no | current page |
| `result.total_page` | Number | no | total page |
| `result.success` | Boolean | no | success or not |
| `result.time_stamp` | String | no | timeStamp |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.order.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051570070' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'create_date_end=2017-10-12+12%3A12%3A12' \\
-d 'create_date_start=2017-10-12+12%3A12%3A12' \\
-d 'modified_date_start=2017-10-12+12%3A12%3A12' \\
-d 'order_status_list=SELLER_PART_SEND_GOODS' \\
-d 'buyer_login_id=test_id' \\
-d 'page_size=20' \\
-d 'modified_date_end=2017-10-12+12%3A12%3A12' \\
-d 'current_page=1' \\
-d 'order_status=SELLER_PART_SEND_GOODS' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.order.get')
request.add_api_param('create_date_end', '2017-10-12 12:12:12')
request.add_api_param('create_date_start', '2017-10-12 12:12:12')
request.add_api_param('modified_date_start', '2017-10-12 12:12:12')
request.add_api_param('order_status_list', 'SELLER_PART_SEND_GOODS')
request.add_api_param('buyer_login_id', 'test_id')
request.add_api_param('page_size', '20')
request.add_api_param('modified_date_end', '2017-10-12 12:12:12')
request.add_api_param('current_page', '1')
request.add_api_param('order_status', 'SELLER_PART_SEND_GOODS')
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
 "left_send_good_day": "1",
 "gmt_create": "2017-10-12 12:12:12",
 "frozen_status": "IN_FROZEN",
 "logistics_status": "NO_LOGISTICS",
 "order_status": "PLACE_ORDER_SUCCESS",
 "order_detail_url": "http",
 "left_send_good_min": "1",
 "timeout_left_time": "120340569",
 "left_send_good_hour": "1",
 "buyer_login_id": "test",
 "product_list": [
 {
 "buyer_signer_last_name": "1",
 "product_count": "1",
 "memo": "1",
 "freight_commit_day": "27",
 "delivery_time": "5-10",
 "issue_mode": "w",
 "money_back3x": "false",
 "can_submit_issue": "false",
 "product_snap_url": "http://www.aliexpress.com:1080/snapshot/null.html?orderId\\\=1160045860056286",
 "product_id": "2356980",
 "total_product_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "show_status": "PLACE_ORDER_SUCCESS",
 "logistics_type": "EMS",
 "product_img_url": "http://g03.a.alicdn.com/kf/images/eng/no_photo.gif",
 "logistics_service_name": "EMS",
 "goods_prepare_time": "3",
 "fund_status": "WAIT_SELLER_CHECK",
 "afflicate_fee_rate": "0.03",
 "product_standard": "test_standard",
 "issue_status": "END_ISSUE",
 "product_unit_price": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "product_unit": "piece",
 "product_name": "mobile",
 "buyer_signer_first_name": "1",
 "escrow_fee_rate": "0.01",
 "send_goods_time": "2017-10-12 12:12:12",
 "child_id": "23457890",
 "send_goods_operator": "WAREHOUSE_SEND_GOODS",
 "son_order_status": "PLACE_ORDER_SUCCESS",
 "logistics_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "sku_code": "12",
 "order_id": "222222"
 }
 ],
 "seller_login_id": "cn1234",
 "gmt_send_goods_time": "2017-10-12 12:12:12",
 "gmt_pay_time": "2017-10-12 12:12:12",
 "end_reason": "buyer_confirm_goods",
 "fund_status": "WAIT_SELLER_CHECK",
 "pay_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "biz_type": "AE_RECHARGE",
 "loan_amount": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "issue_status": "END_ISSUE",
 "offline_pickup_type": "RU_OFFLINE_SELF_PICK_UP_EXPRESSION",
 "buyer_signer_fullname": "test",
 "escrow_fee_rate": "1",
 "payment_type": "ebanx101",
 "gmt_update": "2017-10-12 12:12:12",
 "seller_operator_login_id": "cn1234",
 "has_request_loan": "false",
 "phone": "false",
 "logisitcs_escrow_fee_rate": "1",
 "escrow_fee": {
 "amount": "1.01",
 "currency_code": "USD"
 },
 "seller_signer_fullname": "cn1234",
 "order_id": "1160045860056286"
 }
 ],
 "time_stamp": "1",
 "total_count": "1",
 "success": "true",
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
| `isp.50001` | query order fail | query order fail, please try again |
| `10002` | Login id is empty/null | The current type of order does not support querying. At present, this interface only supports querying 1. POP (including semi custodial), 2. Overseas custodial type transaction order information |
| `F00-10-10000-001` | query fail, please try again | query fail, please try again |
