# request to change product online/offline status

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1637

## Overview

request to change online/offline status for overseas product

- **Last modified**: 2024-06-25 13:52:19
- **Views**: 2527
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.status.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | String | yes | refer to global.seller.relation.query |
| `product_id` | String | yes | product id |
| `channel` | String | yes | refer to global.seller.relation.query |
| `product_opt_type` | String | yes | ON_SHELF/OFF_SHELF |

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
| `product_id` | Number | no | product id |
| `success` | Boolean | no | if operation success |
| `errorMessage` | String | no | err msg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.status.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051567264' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'product_id=123' \\
-d 'channel=AE_GLOBAL' \\
-d 'product_opt_type=ON_SHELF' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.status.update')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('product_id', '123')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('product_opt_type', 'ON_SHELF')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "product_id": "123",
 "errorMessage": "null",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `400025` | 商品当前状态与请求的目标状态一致或存在待审核单据，本次上下架操作无需执行 | 1. Query the product's current status before calling this API: do not send product_opt_type=OFF_SHELF for a product that is already off shelf, nor ON_SHELF for one already on sale. A newly published product that has never been successfully put on shelf cannot be taken off shelf directly — complete the on-shelf operation first. 2. If the product has a change request still under review, wait until the review finishes before changing its status. Also add idempotency/deduplication on your side for repeated on/off-shelf calls with the same product_id. |
