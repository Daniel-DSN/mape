# AE- Local CrossBorder - Edit Stock

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1742

## Overview

AE Local CrossBorder Edit Stock of Single Product

- **Last modified**: 2024-11-19 20:36:55
- **Views**: 2484
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.products.stock.edit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | yes | product ID |
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |
| `channel_seller_id` | Number | yes | seller id. refer to global.seller.relation.query#channel_seller_id find record(s) whose business_type = LOCAL_SERVICE |
| `sku_stocks` | Object | yes | sku to stock relation. A map of one or multi sku stock info. format like {"id":number1,"id":number2}. You can get id in this API:aliexpress.offer.product.query, please refer to aeop_ae_product_s_k_us->id |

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
| `result.time_stamp` | String | yes | timestamp |
| `result.product_id` | Number | yes | product id |
| `result.error_message` | String | yes | sys exception info |
| `result.error_code` | Number | yes | error code |
| `result.modify_count` | Number | yes | modified product count |
| `result.error_code_str` | String | yes | error code str |
| `result.is_success` | Boolean | yes | True when all warehouse stocks are updated successfully.  |
| `result.error_details` | Object[] | yes | error detail |
| `result.error_details.product_ids` | Number[] | yes | productIds |
| `result.error_details.error_message` | String | yes | sys exception info |
| `result.error_details.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.products.stock.edit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051569375' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_id=100010231231' \\
-d 'channel=AE_GLOBAL' \\
-d 'channel_seller_id=6046768601' \\
-d 'sku_stocks=%7B%2214%3A200003699%3B5%3A100014064%22%3A240%2C+%2214%3A200003699%3B5%3A361386%22%3A+220%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.products.stock.edit')
request.add_api_param('product_id', '100010231231')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('channel_seller_id', '6046768601')
request.add_api_param('sku_stocks', '{\\"14:200003699;5:100014064\\":240, \\"14:200003699;5:361386\\": 220}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "exception",
 "time_stamp": "1234123",
 "error_details": [
 {
 "error_message": "exception",
 "product_ids": [],
 "error_code": "0"
 }
 ],
 "modify_count": "1",
 "product_id": "0",
 "error_code_str": "1000123",
 "error_code": "0",
 "is_success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
