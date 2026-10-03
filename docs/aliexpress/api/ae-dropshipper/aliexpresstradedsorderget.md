# buyer query order details

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 524

## Overview

buyers query order details for dropshipper

- **Last modified**: 2022-03-30 15:43:59
- **Views**: 10806
- **Auth type**: 1
- **Path**: `aliexpress.trade.ds.order.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `single_order_query` | Object | yes | order query conditions |
| `single_order_query.order_id` | Number | yes | order id |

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
| `result` | Object | no | order information |
| `result.user_order_amount` | Object | no | order amount in user's pay currency |
| `result.user_order_amount.amount` | String | no | amount |
| `result.user_order_amount.currency_code` | String | no | currency |
| `result.pay_timeout_second` | String | no | seconds for pay expiration, from order created |
| `result.order_paidtime_string` | String | no | order paid time |
| `result.gmt_create` | String | no | order creation time |
| `result.order_status` | String | no | order status |
| `result.logistics_status` | String | no | logistics status |
| `result.order_amount` | Object | no | order amount |
| `result.order_amount.amount` | String | no | amount |
| `result.order_amount.currency_code` | String | no | currency code |
| `result.child_order_list` | Object[] | no | child order list |
| `result.child_order_list.actual_tax_fee` | Object | no | tax amount in user's pay currency |
| `result.child_order_list.actual_tax_fee.amount` | String | no | amount |
| `result.child_order_list.actual_tax_fee.currency_code` | String | no | USD |
| `result.child_order_list.actual_shipping_fee` | Object | no | actual shipping fee = shippingfee - shippingdiscount |
| `result.child_order_list.actual_shipping_fee.amount` | String | no | fee amount  |
| `result.child_order_list.actual_shipping_fee.currency_code` | String | no | currency |
| `result.child_order_list.already_include_tax` | String | no | does the product fee already include tax |
| `result.child_order_list.shipping_fee` | Object | no | shipping fee  |
| `result.child_order_list.shipping_fee.amount` | String | no | amount |
| `result.child_order_list.shipping_fee.currency_code` | String | no | currency |
| `result.child_order_list.sale_discount_fee` | Object | no | sale discount  |
| `result.child_order_list.sale_discount_fee.amount` | String | no | amount |
| `result.child_order_list.sale_discount_fee.currency_code` | String | no | currency |
| `result.child_order_list.sale_fee` | Object | no | sale fee  |
| `result.child_order_list.sale_fee.amount` | String | no | amount |
| `result.child_order_list.sale_fee.currency_code` | String | no | currency |
| `result.child_order_list.actual_fee` | Object | no | actual fee = sale fee - sale discount + actual shipping |
| `result.child_order_list.actual_fee.amount` | String | no | amount |
| `result.child_order_list.actual_fee.currency_code` | String | no | currency |
| `result.child_order_list.shipping_discount_fee` | Object | no | shipping discount |
| `result.child_order_list.shipping_discount_fee.amount` | String | no | amount |
| `result.child_order_list.shipping_discount_fee.currency_code` | String | no | currency |
| `result.child_order_list.end_reason` | String | no | order's end reason CANCELED |
| `result.child_order_list.sku_id` | String | no | SKU id |
| `result.child_order_list.price_include_tax` | String | no | if price include tax |
| `result.child_order_list.end_reason_desc` | String | no | description of end reason |
| `result.child_order_list.product_id` | Number | no | product id |
| `result.child_order_list.product_price` | Object | no | product price |
| `result.child_order_list.product_price.amount` | String | no | amount |
| `result.child_order_list.product_price.currency_code` | String | no | currency code |
| `result.child_order_list.product_name` | String | no | product name |
| `result.child_order_list.product_count` | Number | no | number of products |
| `result.logistics_info_list` | Object[] | no | order logistics information list |
| `result.logistics_info_list.logistics_no` | String | no | logistics tracking number |
| `result.logistics_info_list.logistics_service` | String | no | logistics service |
| `result.store_info` | Object | no | store Information |
| `result.store_info.store_id` | Number | no | store id |
| `result.store_info.store_name` | String | no | store name |
| `result.store_info.store_url` | String | no | store url |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.ds.order.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579076' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'single_order_query=%7B%22order_id%22%3A%2210000001%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.ds.order.get')
request.add_api_param('single_order_query', '{\\"order_id\\":\\"10000001\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "gmt_create": "2018-08-28 05:39:01",
 "order_status": "FUND_PROCESSING",
 "logistics_info_list": [
 {
 "logistics_service": "EMS",
 "logistics_no": "CP0_318495001"
 }
 ],
 "pay_timeout_second": "86400",
 "store_info": {
 "store_id": "1046007",
 "store_name": "John\'s Shoes Shop",
 "store_url": "https://www.aliexpress.com/store/1046007"
 },
 "user_order_amount": {
 "amount": "199.00",
 "currency_code": "USD"
 },
 "order_paidtime_string": "2019-06-03T18:05:47-07:00[America/Los_Angeles]",
 "order_amount": {
 "amount": "199.00",
 "currency_code": "USD"
 },
 "child_order_list": [
 {
 "shipping_discount_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "sale_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "end_reason": "CANCELED",
 "actual_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "product_count": "3",
 "sku_id": "12345",
 "sale_discount_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "product_price": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "price_include_tax": "true",
 "product_name": "John\'s Shoes",
 "shipping_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "actual_shipping_fee": {
 "amount": "299.00",
 "currency_code": "USD"
 },
 "product_id": "2100000012",
 "end_reason_desc": "user cancel",
 "already_include_tax": "true",
 "actual_tax_fee": {
 "amount": "199.00",
 "currency_code": "USD"
 }
 }
 ],
 "logistics_status": "SELLER_SEND_GOODS"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `isv.insufficient-permission` | isv.insufficient-permission | Insufficient permissions，please check the parameters |
| `isp.service-unavailable` | isp.service-unavailable | Service timed out, please try again |
| `isv.invalid-authorization` | isv.invalid-authorization | Accessing data not belonging to you，please check the parameters |
| `InternalError` | InternalError | System error,Need to contact technical support |
