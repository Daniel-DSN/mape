# aliexpress.solution.merchant.profile.get

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 763

## Overview

API for oversea sellers to obtain the normal information, e.g. store id, registration country code.

- **Last modified**: 2022-04-12 10:40:09
- **Views**: 3977
- **Auth type**: 1
- **Path**: `aliexpress.solution.merchant.profile.get`
- **Method**: `GET/POST`

## Request parameters

_(none)_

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
| `country_code` | String | no | country code which the merchant chose when registered |
| `product_posting_forbidden` | Boolean | no | Indicate whether the mechant could post product or not. FALSE means the merchant could normally post product. |
| `merchant_login_id` | String | no | merchant login id of Aliexpress |
| `shop_id` | Number | no | shop id |
| `shop_name` | String | no | shop name |
| `shop_type` | String | no | shop type |
| `shop_url` | String | no | shop url |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.merchant.profile.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559007' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.merchant.profile.get')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "country_code": "ES",
 "product_posting_forbidden": "false",
 "shop_id": "1234321",
 "code": "0",
 "shop_url": "//www.aliexpress.com/store/1234321",
 "shop_type": "official",
 "shop_name": "test store",
 "request_id": "0ba2887315178178017221014",
 "merchant_login_id": "es1329072766xyzq"
}
```
