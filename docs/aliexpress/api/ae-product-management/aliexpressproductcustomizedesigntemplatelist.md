# Query custom design template list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1960

## Overview

Query the new version of the custom design template list

- **Last modified**: 2025-09-10 11:17:51
- **Views**: 1098
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.design.template.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `out_biz_id` | String | no | out Biz Id |
| `page_size` | Number | no | page size |
| `search_key` | String | no | searchKey |
| `page` | Number | no | page |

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
| `result.data` | Object | yes | data |
| `result.data.data` | Object[] | yes | data |
| `result.data.data.out_biz_id` | String | yes | out_biz_id |
| `result.data.data.last_modified_time` | Number | yes | last_modified_time |
| `result.data.data.preview_url` | String | yes | preview_url |
| `result.data.data.name` | String | yes | name |
| `result.data.data.detail_url` | String | yes | detail_url |
| `result.data.data.id` | String | yes | id |
| `result.data.data.deleted` | Boolean | no | 是否已删除 |
| `result.data.page_size` | Number | yes | page size |
| `result.data.current_page` | Number | yes | current page |
| `result.data.total_count` | Number | yes | total count |
| `result.success` | Boolean | yes |  |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.design.template.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051556804' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'out_biz_id=123' \\
-d 'page_size=10' \\
-d 'search_key=%E6%A8%A1%E6%9D%BF1' \\
-d 'page=1' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.design.template.list')
request.add_api_param('out_biz_id', '123')
request.add_api_param('page_size', '10')
request.add_api_param('search_key', '\模\板1')
request.add_api_param('page', '1')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "data": [
 {
 "detail_url": "https://csp.aliexpress.com/xxxx",
 "last_modified_time": "1756882465415",
 "deleted": "false",
 "preview_url": "https://xxx.png",
 "name": "未命名",
 "out_biz_id": "123",
 "id": "12345"
 }
 ],
 "total_count": "61",
 "current_page": "1",
 "page_size": "20"
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
