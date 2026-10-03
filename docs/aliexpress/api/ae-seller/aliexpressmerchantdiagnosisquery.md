# 查询商家店铺诊断问题列表

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1320

## Overview

提供商家体检状态及预警信息。

- **Last modified**: 2023-07-14 16:33:44
- **Views**: 1838
- **Auth type**: 1
- **Path**: `aliexpress.merchant.diagnosis.query`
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
| `response` | Object | yes | 结果 |
| `response.success` | Boolean | yes | 调用结果 |
| `response.error_message` | String | yes | 错误信息 |
| `response.diagnosisResult` | Object | yes | 体检结果 |
| `response.diagnosisResult.level` | Object | yes | 体检等级 |
| `response.diagnosisResult.level.levelCode` | Number | yes | 体检等级。0：健康；100：一般；200：严重；300：店铺冻结；400：关店 |
| `response.diagnosisResult.level.name` | String | yes | 体检等级名称 |
| `response.diagnosisResult.issue_num` | Number | yes | 问题数量 |
| `response.diagnosisResult.action_url` | String | yes | 处理链接 |
| `response.diagnosisResult.shop_status_desc` | String | yes | 店铺体检状态 |
| `response.error_code` | String | yes | 错误码 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.diagnosis.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051595437' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.diagnosis.query')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "response": {
 "error_message": "system error",
 "success": "true",
 "error_code": "401",
 "diagnosisResult": {
 "action_url": "https://csp.aliexpress.com/",
 "level": {
 "levelCode": "100",
 "name": "严重"
 },
 "issue_num": "3",
 "shop_status_desc": "健康"
 }
 },
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `ISP ERROR` | The account which gives the authorization doesn't exist. Please check the authorization account. | Check whether this account is available |
