# AE - Local Crossborder - Product Status Update

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1745

## Overview

AE Local Crossborder Apply Product onshelf/ offshelf

- **Last modified**: 2024-11-19 20:37:13
- **Views**: 1802
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.product.status.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | String | yes | refer to global.seller.relation.query |
| `product_opt_type` | String | yes | ON_SHELF/OFF_SHELF |
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the overseas hosted store channel_seller_id with business_type = AE_GLOBAL |
| `product_id` | Number | yes | product id |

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
| `product_id` | Number | yes | product id |
| `success` | Boolean | yes | if operation success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.product.status.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051568857' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel=AE_GLOBAL' \\
-d 'product_opt_type=ON_SHELF' \\
-d 'channel_seller_id=6046768601' \\
-d 'product_id=101232323232' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.product.status.update')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('product_opt_type', 'ON_SHELF')
request.add_api_param('channel_seller_id', '6046768601')
request.add_api_param('product_id', '101232323232')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "product_id": "100123123123",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `500023` | It is forbidden to remove products from the shelves during the event. Please do not call | It is forbidden to remove products from the shelves during the event. Please do not call |
