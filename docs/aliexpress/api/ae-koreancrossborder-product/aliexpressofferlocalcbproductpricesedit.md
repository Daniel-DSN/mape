# AE - Local CrossBorder - Product Price Edit

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1739

## Overview

AE Local CrossBorder Product Price Edit

- **Last modified**: 2024-11-19 20:36:43
- **Views**: 2533
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.product.prices.edit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `sku_id2_price_map` | Object | yes | sku to price relation. A map of one or multi sku price info. format like {"id1":price1,"id2":price2}. You can get id in this API:aliexpress.offer.product.query, please refer to aeop_ae_product_s_k_us->id |
| `product_id` | Number | yes | product id |
| `channel` | String | yes | refer to global.seller.relation.query |
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the overseas hosted store channel_seller_id with business_type = AE_GLOBAL |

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
| `result.error_message` | String | yes | error message |
| `result.error_code` | Number | yes | 0 |
| `result.modify_count` | Number | yes | modified product count. Note it is not modified sku count.  |
| `result.error_code_str` | String | yes | error message (string) |
| `result.is_success` | Boolean | yes | if invoke api success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.product.prices.edit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051568768' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'sku_id2_price_map=%7B+%2214%3A193%22%3A+%220.6%22%2C%2214%3A175%22%3A+%220.9%22%7D' \\
-d 'product_id=10123123123' \\
-d 'channel=AE_GLOBAL' \\
-d 'channel_seller_id=6046768601' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.product.prices.edit')
request.add_api_param('sku_id2_price_map', '{ \\"14:193\\": \\"0.6\\",\\"14:175\\": \\"0.9\\"}')
request.add_api_param('product_id', '10123123123')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('channel_seller_id', '6046768601')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "null",
 "time_stamp": "12312381",
 "modify_count": "1",
 "product_id": "10123123123",
 "error_code_str": "0",
 "error_code": "0",
 "is_success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
