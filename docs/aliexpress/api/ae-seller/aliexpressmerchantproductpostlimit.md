# Query product posting limit (Only for CN seller)

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1760

## Overview

Query the monthly and overall limits on product postings.
(Only for CN seller)

- **Last modified**: 2024-12-19 20:56:21
- **Views**: 3000
- **Auth type**: 1
- **Path**: `aliexpress.merchant.product.post.limit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | channel seller id, which could be fetched by global.seller.relation.query |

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
| `result.seller_product_limit_data` | Object | yes | limit on the number of products that seller can manage. |
| `result.seller_product_limit_data.product_current_month_limit_num` | Number | yes | monthly limit on the number of products for sellers |
| `result.seller_product_limit_data.product_total_limit_num` | Number | yes | overall limit on the number of products for sellers |
| `result.seller_product_limit_data.product_total_online_num` | Number | yes | number of online products in total |
| `result.seller_product_limit_data.product_total_audit_num` | Number | yes | number of products being audited in total |
| `result.seller_product_limit_data.product_current_month_pub_num` | Number | yes | number of online products within the current month |
| `result.success` | Boolean | yes | success |
| `result.error_message` | String | yes | error message |
| `result.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.product.post.limit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051587973' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=12345' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.product.post.limit')
request.add_api_param('channel_seller_id', '12345')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "SYSTEM_ERROR",
 "success": "true",
 "error_code": "SYSTEM_ERROR",
 "seller_product_limit_data": {
 "product_current_month_limit_num": "10000",
 "product_total_audit_num": "53",
 "product_total_online_num": "1002",
 "product_current_month_pub_num": "7",
 "product_total_limit_num": "10000"
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `SYSTEM_ERROR` | 查询卖家发品上限失败，请重试 |  Please try again later |
| `INVALID_PARAMS` | seller id 不可为空 | Please verify whether it is a valid seller id or channel seller id |
