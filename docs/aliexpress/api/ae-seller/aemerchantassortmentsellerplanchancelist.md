# 分页查指定商机的所有机会信息

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 978

## Overview

分页查指定商机的所有机会信息

- **Last modified**: 2022-07-21 10:34:53
- **Views**: 1972
- **Auth type**: 1
- **Path**: `ae.merchant.assortment.seller.plan.chance.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `planId` | Number | yes | 补品计划id |
| `current` | Number | yes | 页码，从1开始 |
| `pageSize` | Number | yes | 每页数量 |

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
| `result.data` | Object | yes | 数据 |
| `result.data.page_info` | Object | yes | 页面信息 |
| `result.data.page_info.current` | Number | yes | 现在第几页 |
| `result.data.page_info.total` | Number | yes | 一共多少页 |
| `result.data.page_info.page_size` | Number | yes | 每页多少 |
| `result.data.data_source` | Object[] | yes | 数据 |
| `result.data.data_source.total_ranking` | Number | yes | - |
| `result.data.data_source.oemi` | String | yes | - |
| `result.data.data_source.country` | String | yes | - |
| `result.data.data_source.trims` | String | yes | - |
| `result.data.data_source.model` | String | yes | - |
| `result.data.data_source.plan_id` | String | yes | - |
| `result.data.data_source.star_grade` | Number | yes | - |
| `result.data.data_source.make` | String | yes | - |
| `result.data.data_source.years` | String | yes | - |
| `result.success` | Boolean | yes | 是否成功 |
| `result.error_code` | String | yes | 错误码 |
| `result.type` | String | yes | 错误类型 |
| `result.error` | String | yes | 错误 |

## Request example (cURL)

```bash
curl -X POST url + 'ae.merchant.assortment.seller.plan.chance.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051590092' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'planId=1' \\
-d 'current=1' \\
-d 'pageSize=20' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('ae.merchant.assortment.seller.plan.chance.list')
request.add_api_param('planId', '1')
request.add_api_param('current', '1')
request.add_api_param('pageSize', '20')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "page_info": {
 "current": "1",
 "total": "12",
 "page_size": "20"
 },
 "data_source": [
 {
 "oemi": "null",
 "country": "CA",
 "trims": "-",
 "model": "CIVIC",
 "make": "HONDA",
 "total_ranking": "41",
 "plan_id": "null",
 "years": "2020",
 "star_grade": "1"
 }
 ]
 },
 "success": "true",
 "error_code": "null",
 "type": "null",
 "error": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
