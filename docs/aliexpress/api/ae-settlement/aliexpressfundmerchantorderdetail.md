# AEFundOrderDetail

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1779

## Overview

AEFundOrderDetail

- **Last modified**: 2025-02-11 19:30:03
- **Views**: 5574
- **Auth type**: 1
- **Path**: `aliexpress.fund.merchant.orderdetail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `orderId` | String | no | orderId |
| `pageSize` | Number | yes | pageSize |
| `currentPage` | Number | yes | currentPage |
| `timeSelect` | Object | no | timeSelect |
| `timeSelect.startTimestamp` | Number | no | startTimestamp |
| `timeSelect.endTimestamp` | Number | no | endTimestamp |
| `timeSelect.statType` | String | no | statType |
| `settleStatus` | String | no | settleStatus |
| `additionalParameter` | Object | no | additionalParameter |
| `additionalParameter.sellingRegion` | String | no | sellingRegion |
| `additionalParameter.orderType` | String | no | orderType |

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
| `result` | Object | yes | result |
| `result.data` | Object | yes | data |
| `result.data.total_number` | Number | yes | totalNumber |
| `result.data.order_detail` | Object[] | yes | orderDetail |
| `result.data.order_detail.order_amount` | Number | yes | orderAmount |
| `result.data.order_detail.order_id` | String | yes | orderId |
| `result.data.order_detail.unsettled_amount` | Number | yes | unsettledAmount |
| `result.data.order_detail.fee_type` | String | yes | feeType |
| `result.data.order_detail.payment_time` | Number | yes | paymentTime |
| `result.data.order_detail.refund_amount_before_settlement` | Number | yes | refundAmountBeforeSettlement |
| `result.data.order_detail.settled_amount` | Number | yes | settledAmount |
| `result.data.order_detail.product_info` | Object | yes | productInfo |
| `result.data.order_detail.product_info.product_title` | String | yes | productTitle |
| `result.data.order_detail.product_info.quantity` | Number | yes | quantity |
| `result.data.order_detail.product_info.product_id` | String | yes | productId |
| `result.data.order_detail.product_info.sku_desc` | String | yes | skuDesc |
| `result.data.order_detail.currency` | String | no | currency |
| `result.data.order_detail.receipt_confirmation_time` | Number | no | receipt_confirmation_time |
| `result.data.order_detail.delivery_time` | Number | no | delivery_time |
| `result.data.order_detail.un_settled_reason` | String | no | un_settled_reason |
| `result.data.order_detail.platformCommissionAmount` | Number | no | platformCommissionAmount |
| `result.data.order_detail.platformCommissionRefundAmount` | Number | no | platformCommissionRefundAmount |
| `result.success` | Boolean | yes | success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.fund.merchant.orderdetail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051573176' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'orderId=123' \\
-d 'pageSize=20' \\
-d 'currentPage=1' \\
-d 'timeSelect=%7B%22statType%22%3A%22payTime%22%2C%22endTimestamp%22%3A%22172900000000%22%2C%22startTimestamp%22%3A%22172900000000%22%7D' \\
-d 'settleStatus=completed' \\
-d 'additionalParameter=%7B%22orderType%22%3A%22POP%22%2C%22sellingRegion%22%3A%22AEG%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.fund.merchant.orderdetail')
request.add_api_param('orderId', '123')
request.add_api_param('pageSize', '20')
request.add_api_param('currentPage', '1')
request.add_api_param('timeSelect', '{\\"statType\\":\\"payTime\\",\\"endTimestamp\\":\\"172900000000\\",\\"startTimestamp\\":\\"172900000000\\"}')
request.add_api_param('settleStatus', 'completed')
request.add_api_param('additionalParameter', '{\\"orderType\\":\\"POP\\",\\"sellingRegion\\":\\"AEG\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "total_number": "11",
 "order_detail": [
 {
 "un_settled_reason": "other",
 "payment_time": "1728565066051",
 "platformCommissionRefundAmount": "123",
 "product_info": {
 "sku_desc": "[{\\"valueId\\":173,\\"valueText\\":\\"Blue\\",\\"propertyName\\":\\"Color\\",\\"isCustom\\":true,\\"propertyId\\":14,\\"order\\":2}]",
 "quantity": "1",
 "product_id": "1005004573233956",
 "product_title": "test0303"
 },
 "platformCommissionAmount": "123",
 "fee_type": "logistics",
 "delivery_time": "1728565066051",
 "refund_amount_before_settlement": "21",
 "settled_amount": "0",
 "order_amount": "21",
 "unsettled_amount": "0",
 "currency": "BRL",
 "order_id": "1108202950093697",
 "receipt_confirmation_time": "1728565066051"
 }
 ]
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
