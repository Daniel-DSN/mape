# AE DS Category Tree Get

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 7634

## Overview

AE DS Category Tree Get

- **Last modified**: 2026-07-07 19:27:48
- **Views**: 2190
- **Auth type**: 1
- **Path**: `aliexpress.ds.category.tree.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `lang` | String | yes | language |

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
| `rsp_code` | Number | no | response code |
| `rsp_msg` | String | no | response message |
| `result` | String | no | result |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.category.tree.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051577644' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'lang=en_US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.category.tree.get')
request.add_api_param('lang', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": "[ { \\"children\\": [ { \\"children\\": [ { \\"level\\": 3, \\"name\\": \\"油\\", \\"id\\": 200181142, \\"isleaf\\": true }, { \\"children\\": [ { \\"level\\": 4, \\"name\\": \\"冰冻果子露和冰\\", \\"id\\": 201374004, \\"isleaf\\": true }, { \\"level\\": 4, \\"name\\": \\"奶油状\\", \\"id\\": 201372202, \\"isleaf\\": true }, // ... 更多4级类目 ], \\"level\\": 3, \\"name\\": \\"冰淇淋\\", \\"id\\": 201372003, \\"isleaf\\": false } ], \\"level\\": 2, \\"name\\": \\"杂货\\", \\"id\\": 200180142, \\"isleaf\\": false, \\"_children_truncated\\": \\"共 15 个子节点，仅展示前 2 个\\" }, // ... 更多2级类目 ], \\"level\\": 1, \\"name\\": \\"食品\\", \\"id\\": 2, \\"isleaf\\": false, \\"_children_truncated\\": \\"共 21 个子节点，仅展示前 2 个\\" }, // ... 更多一级类目 ]",
 "code": "0",
 "rsp_code": "200",
 "rsp_msg": "Call succeeds",
 "request_id": "0ba2887315178178017221014"
}
```
