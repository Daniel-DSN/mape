# query customize info audit result

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Custmize
- **docId**: 1762

## Overview

query customize info audit result

- **Last modified**: 2024-12-24 15:38:29
- **Views**: 1461
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.info.audit.result.query`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | 入参 |
| `param0.customize_info_id` | Number | yes | 定制数据主键ID |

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
| `result.data.customize_info_has_risk` | Boolean | yes | 定制内容是否有风险 |
| `result.data.customize_info_id` | Number | yes | 定制数据主键ID |
| `result.data.customize_info_finish_audit` | Boolean | yes | 定制内容是否已完成审核 |
| `result.success` | Boolean | yes | 是否成功 |
| `result.error_code` | String | yes | 错误码 |
| `result.error_msg` | String | yes | 错误描述 |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.customize.product.info.audit.result.query?timestamp=1791051576937&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&param0=%7B%22customize_info_id%22%3A%22123%22%7D'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.info.audit.result.query','GET')
request.add_api_param('param0', '{\\"customize_info_id\\":\\"123\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_msg": "null",
 "data": {
 "customize_info_finish_audit": "true",
 "customize_info_has_risk": "false",
 "customize_info_id": "123"
 },
 "success": "true",
 "error_code": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
