# Custom product font/color query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1785

## Overview

Custom product font/color query

- **Last modified**: 2025-02-13 17:27:10
- **Views**: 2039
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.font.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `queryType` | String | yes | queryType |
| `language` | String | yes | language |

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
| `result.msg_code` | Boolean | yes | 错误码 |
| `result.success` | Object | yes | 是否成功 |
| `result.msg_info` | String | yes | 错误信息 |
| `result.model` | String | yes | 返回数据 |
| `result.model.data_list` | Object[] | yes | 数据列表 |
| `result.model.data_list.label` | String | yes | label |
| `result.model.data_list.rgb` | String | yes | 颜色rgb |
| `result.model.data_list.value` | String | yes | value |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.font.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559779' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'queryType=color' \\
-d 'language=en_US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.font.query')
request.add_api_param('queryType', 'color')
request.add_api_param('language', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg_code": "msg_code",
 "success": {},
 "msg_info": "msg_info",
 "model": {
 "data_list": [
 {
 "label": "金色",
 "rgb": "255,215,0",
 "value": "#FFD700"
 }
 ]
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
