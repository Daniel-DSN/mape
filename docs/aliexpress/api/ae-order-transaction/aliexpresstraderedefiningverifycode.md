# seller verify code

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 1767

## Overview

seller verify code

- **Last modified**: 2025-01-02 16:30:10
- **Views**: 1960
- **Auth type**: 1
- **Path**: `aliexpress.trade.redefining.verifycode`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param_1` | Object | yes | Detailed reference is as follows |
| `param_1.order_id` | Number | yes | order id |
| `param_1.code` | String | yes | code |
| `param_1.biz_type` | String | yes | The code business type |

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
| `is_success` | Boolean | no | isSuccess，true or false |
| `error_code` | Number | no | Error code: 200 other error; 300 unknown exception; 310 code does not match the order; 320 code status error, cannot be verified; |
| `memo` | String | no | errorMsg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.redefining.verifycode' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051572876' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param_1=%7B%22code%22%3A%22%E2%80%9C1Q2W3E%5C%22%22%2C%22biz_type%22%3A%22%5C%22mart%5C%22%22%2C%22order_id%22%3A%2212345678%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.redefining.verifycode')
request.add_api_param('param_1', '{\\"code\\":\\"\“1Q2W3E\\\\\\"\\",\\"biz_type\\":\\"\\\\\\"mart\\\\\\"\\",\\"order_id\\":\\"12345678\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "memo": "verify code fail!",
 "error_code": "200",
 "is_success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
