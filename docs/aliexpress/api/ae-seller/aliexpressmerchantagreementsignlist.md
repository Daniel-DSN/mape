# query merchant agreement sign list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1884

## Overview

query merchant agreement sign result

- **Last modified**: 2025-05-20 18:37:08
- **Views**: 1274
- **Auth type**: 1
- **Path**: `aliexpress.merchant.agreement.sign.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | channel seller id |
| `agreement_id_list` | Number[] | yes | agreement id list |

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
| `result` | Object | yes | 响应结果 |
| `result.data` | Object[] | yes | 数据 列表为空或没有指定协议ID的数据时表示商家未签署该协议 |
| `result.data.sign_status` | Number | no | 签署状态 0-已过期 1-未签署 2-已签署 |
| `result.data.agreement_id` | Number | no | 协议ID |
| `result.success` | Boolean | yes | 成功标识 |
| `result.error_code` | String | yes | 错误码 |
| `result.error` | String | yes | 错误描述 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.agreement.sign.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051585090' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=200042360' \\
-d 'agreement_id_list=%5B57%5D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.agreement.sign.list')
request.add_api_param('channel_seller_id', '200042360')
request.add_api_param('agreement_id_list', '[57]')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": [
 {
 "agreement_id": "57",
 "sign_status": "2"
 }
 ],
 "success": "true",
 "error_code": "null",
 "error": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
