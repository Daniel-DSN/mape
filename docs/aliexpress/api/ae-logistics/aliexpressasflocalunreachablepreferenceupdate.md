# Unreachable Preference Update

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 2010

## Overview

You can set the unreachable preference through this interface.

- **Last modified**: 2026-01-06 15:32:32
- **Views**: 1267
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.unreachable.preference.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `countryCode` | String | yes | Country Code |
| `locale` | String | no | Locale |
| `dealType` | String | yes | Handling method (DESTROY / UNREACHABLE_RETURN) |
| `returnAmount` | String | no | Return threshold amount, processing method = Return mandatory fields |
| `returnAmountCurrency` | String | no | Return threshold amount currency，processing method = Return mandatory fields |
| `channelSellerId` | String | no | channel Seller Id |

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
| `result` | Object | no | result |
| `result.success` | String | no | success |
| `result.errorMessage` | String | no | Error Message |
| `result.errorCode` | String | no | Error Code |
| `result.data` | String | no | data |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.unreachable.preference.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051544647' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'countryCode=CN' \\
-d 'locale=zh_CN' \\
-d 'dealType=DESTROY' \\
-d 'returnAmount=100' \\
-d 'returnAmountCurrency=CNY' \\
-d 'channelSellerId=200042360' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.unreachable.preference.update')
request.add_api_param('countryCode', 'CN')
request.add_api_param('locale', 'zh_CN')
request.add_api_param('dealType', 'DESTROY')
request.add_api_param('returnAmount', '100')
request.add_api_param('returnAmountCurrency', 'CNY')
request.add_api_param('channelSellerId', '200042360')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": "data",
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
