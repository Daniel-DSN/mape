# query customize template list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1962

## Overview

query customize template list

- **Last modified**: 2025-09-10 11:32:51
- **Views**: 1083
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.template.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `page_size` | Number | no | 页大小 |
| `search_key` | String | no | 搜索关键字 |
| `page` | Number | no | 页码 |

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
| `result.data.data` | Object[] | yes | 数据 |
| `result.data.data.last_modified_time` | Number | yes | 修改时间 |
| `result.data.data.preview_url` | String | yes | 定制模板预览图 |
| `result.data.data.name` | String | yes | 定制模板名称 |
| `result.data.data.sub_id` | String | yes | 定制模板快照ID，每次更新定制模板将生成新的快照ID ，但模板主ID始终不变 |
| `result.data.data.main_id` | String | yes | 定制模板主ID，用于商品绑定模板，每次更新模板后此ID不变 |
| `result.data.page_size` | Number | yes | 页大小 |
| `result.data.current_page` | Number | yes | 当前页 |
| `result.data.total_count` | Number | yes | 总数 |
| `result.success` | Boolean | yes | 是否成功 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.template.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051556685' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'page_size=10' \\
-d 'search_key=%E6%A8%A1%E6%9D%BF1' \\
-d 'page=1' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.template.list')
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
 "last_modified_time": "1756816078806",
 "preview_url": "https://xxx.png",
 "sub_id": "1234",
 "name": "定制模板1",
 "main_id": "1234"
 }
 ],
 "total_count": "39",
 "current_page": "1",
 "page_size": "20"
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
