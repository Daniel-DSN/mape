# query the content of the new design template

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1961

## Overview

query the content of the new design template

- **Last modified**: 2025-09-10 11:32:07
- **Views**: 1084
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.design.template.detail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `need_content` | Boolean | no | 是否需要设计模板内容 |
| `template_id` | Number | no | 设计模板ID |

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
| `result.data.out_biz_id` | String | yes | 外部业务ID |
| `result.data.deleted` | Boolean | yes | 设计模版是否删除 |
| `result.data.expired` | Boolean | yes | 设计模版是否过期 |
| `result.data.last_modified_time` | Number | yes | 设计模板修改时间 |
| `result.data.preview_url` | String | yes | 设计模板预览图 |
| `result.data.name` | String | yes | 设计模板名称 |
| `result.data.detail_url` | String | yes | 设计模板详情URL |
| `result.data.id` | String | yes | 设计模板ID |
| `result.data.content` | String | no | 设计模板内容 |
| `result.success` | Boolean | yes | 是否成功 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.design.template.detail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051557526' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'need_content=true' \\
-d 'template_id=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.design.template.detail')
request.add_api_param('need_content', 'true')
request.add_api_param('template_id', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "detail_url": "https://csp.aliexpress.com/xxxx",
 "deleted": "false",
 "expired": "false",
 "last_modified_time": "1756884725360",
 "preview_url": "https://xxx.png",
 "name": "设计模板1",
 "out_biz_id": "123",
 "id": "123",
 "content": "{}"
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
