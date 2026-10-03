# search event report

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1732

## Overview

Used for report business event to help analysis out-site business CR. Will use AI to analysis the reported data and help you optimize your business 

- **Last modified**: 2024-11-05 15:54:36
- **Views**: 3655
- **Auth type**: 0
- **Path**: `aliexpress.ds.search.event.report`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `report_text` | String | yes | out site event, for business analysis |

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
| `code` | String | no | code |
| `msg` | String | no | msg |
| `data` | String | no | data |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.search.event.report' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051581340' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'report_text=time%3D1640966400123%26event%3DEXP' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.search.event.report')
request.add_api_param('report_text', 'time=1640966400123&event=EXP')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "msg": "msg",
 "code": "0",
 "data": "data",
 "request_id": "0ba2887315178178017221014"
}
```
