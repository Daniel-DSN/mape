# 指定商机的下载

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 979

## Overview

指定商机的下载

- **Last modified**: 2022-07-21 10:34:54
- **Views**: 1560
- **Auth type**: 1
- **Path**: `ae.merchant.assortment.seller.plan.chance.download`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `planId` | Number | yes | 补品计划id |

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
| `result` | Object | yes | 结果 |
| `result.data` | String | yes | 下载链接 |
| `result.success` | Boolean | yes | 是否成功 |
| `result.error_code` | String | yes | 错误码 |
| `result.type` | String | yes | 错误类型 |
| `result.error` | String | yes | 错误 |

## Request example (cURL)

```bash
curl -X POST url + 'ae.merchant.assortment.seller.plan.chance.download' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051594729' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'planId=2678378' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('ae.merchant.assortment.seller.plan.chance.download')
request.add_api_param('planId', '2678378')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": "https://ae02.alicdn.com/kf/Sb0cd1b174c334f938bcafabfd7a79d8ch.xlsx",
 "success": "true",
 "error_code": "-",
 "type": "-",
 "error": "-"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
