# ds member benefit get

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1693

## Overview

The API for querying member benefit detail

- **Last modified**: 2024-08-27 20:40:05
- **Views**: 4222
- **Auth type**: 0
- **Path**: `aliexpress.ds.member.benefit.get`
- **Method**: `GET/POST`

## Request parameters

_(none)_

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `rsp_msg` | String | no | rsp_msg |
| `rsp_code` | String | no | rsp_code |
| `result` | Object[] | no | result |
| `result.code` | String | no | benefit code |
| `result.title` | String | no | benefit title |
| `result.canApply` | String | no | flag if can apply the benefit |
| `result.canBenefit` | String | no | flag if already own the benefit |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.member.benefit.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579222' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.member.benefit.get')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": [
 {
 "canApply": "true",
 "code": "auto-pay",
 "title": "auto-pay",
 "canBenefit": "true"
 }
 ],
 "code": "0",
 "rsp_code": "rsp_code",
 "rsp_msg": "rsp_msg",
 "request_id": "0ba2887315178178017221014"
}
```
