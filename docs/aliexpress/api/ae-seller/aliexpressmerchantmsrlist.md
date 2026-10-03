# query msr list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1683

## Overview

query msr list

- **Last modified**: 2024-08-14 19:04:42
- **Views**: 2565
- **Auth type**: 1
- **Path**: `aliexpress.merchant.msr.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | 渠道seller id,不填则默认使用当前登录卖家id （可以在这个API中查询：global.seller.relation.query) |
| `channel` | String | no | 渠道,填了渠道seller id就需要填渠道信息，跨境为AE_GLOBAL, 本地为AE_LOCAL（可以在这个API中查询：global.seller.relation.query） |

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
| `result.data` | Object[] | yes | msr list |
| `result.data.id` | Number | no | id |
| `result.data.name` | String | no | name |
| `result.data.country` | String | no | country |
| `result.success` | Boolean | yes | success |
| `result.error_code` | String | yes | error code |
| `result.error` | String | yes | error |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.msr.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051585869' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=200042360' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.msr.list')
request.add_api_param('channel_seller_id', '200042360')
request.add_api_param('channel', 'AE_GLOBAL')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": [
 {
 "country": "TR/EU",
 "name": "name",
 "id": "123"
 }
 ],
 "success": "true",
 "error_code": "null",
 "error": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
