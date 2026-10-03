# 查询AE商家隐私文件

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1293

## Overview

查询AE商家隐私文件

- **Last modified**: 2023-05-30 14:10:45
- **Views**: 1686
- **Auth type**: 0
- **Path**: `aliexpress.merchant.private.file.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | param |
| `param0.file_name` | String | yes | 读取的文件id |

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
| `result` | Object | yes | 返回包装对象 |
| `result.code` | String | yes | 错误code |
| `result.data` | Object | yes | 返回对象 |
| `result.data.file_name` | String | yes | 文件名 |
| `result.data.content` | String | yes | 文件字节流数据 |
| `result.ret_success` | Boolean | yes | 请求结果 |
| `result.error_message` | String | yes | error_message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.private.file.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051595822' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22file_name%22%3A%22Sd58fdfb7d1f84ef9ab696ebd46b43168D.png%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.private.file.get')
request.add_api_param('param0', '{\\"file_name\\":\\"Sd58fdfb7d1f84ef9ab696ebd46b43168D.png\\"}')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "null",
 "code": "null",
 "data": {
 "file_name": "Sd58fdfb7d1f84ef9ab696ebd46b43168D.png",
 "content": "abcde"
 },
 "ret_success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
