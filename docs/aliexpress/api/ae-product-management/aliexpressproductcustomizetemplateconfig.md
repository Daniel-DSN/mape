# query customize template config

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1965

## Overview

query customize template config

- **Last modified**: 2025-09-10 12:07:04
- **Views**: 1056
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.template.config`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `biz_key` | String | no | 业务KEY |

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
| `result` | Object | yes |  |
| `result.data` | Object | yes |  |
| `result.data.biz_key` | String | yes |  |
| `result.data.value` | Object | no | 字体相关参数 |
| `result.success` | Boolean | yes |  |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.template.config' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051556754' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'biz_key=customize-font' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.template.config')
request.add_api_param('biz_key', 'customize-font')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "biz_key": "customize-font",
 "value": {}
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
