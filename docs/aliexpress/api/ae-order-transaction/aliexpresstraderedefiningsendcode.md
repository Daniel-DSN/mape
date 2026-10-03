# send code

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 1822

## Overview

send code

- **Last modified**: 2025-04-17 17:10:34
- **Views**: 1961
- **Auth type**: 1
- **Path**: `aliexpress.trade.redefining.sendcode`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param_1` | Object | yes | param |
| `param_1.biz_type` | String | yes | business type |
| `param_1.order_id` | Number | yes | order id |
| `param_1.send_code_list` | Object[] | yes | send code list |
| `param_1.send_code_list.order_line_id` | Number | yes | order line id |
| `param_1.send_code_list.code_list` | Object[] | yes | code list |
| `param_1.send_code_list.code_list.code` | String | yes | code, ciphertext |
| `param_1.send_code_list.code_list.expire_time` | String | yes | expire time |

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
| `is_success` | Boolean | no | success or fail |
| `error_code` | Number | no | errorCode：200 other；210 order closed；310 orderNotExist；320 sellerNotMatch |
| `memo` | String | no | memo |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.redefining.sendcode' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051572995' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param_1=%7B%22biz_type%22%3A%22+mega%22%2C%22send_code_list%22%3A%5B%7B%22order_line_id%22%3A%221111112%22%2C%22code_list%22%3A%5B%7B%22code%22%3A%22xxxxx%22%2C%22expire_time%22%3A%221744371921000%22%7D%2C%7B%22code%22%3A%22xxxxx%22%2C%22expire_time%22%3A%221744371921000%22%7D%5D%7D%2C%7B%22order_line_id%22%3A%221111112%22%2C%22code_list%22%3A%5B%7B%22code%22%3A%22xxxxx%22%2C%22expire_time%22%3A%221744371921000%22%7D%2C%7B%22code%22%3A%22xxxxx%22%2C%22expire_time%22%3A%221744371921000%22%7D%5D%7D%5D%2C%22order_id%22%3A%221111111%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.redefining.sendcode')
request.add_api_param('param_1', '{\\"biz_type\\":\\" mega\\",\\"send_code_list\\":[{\\"order_line_id\\":\\"1111112\\",\\"code_list\\":[{\\"code\\":\\"xxxxx\\",\\"expire_time\\":\\"1744371921000\\"},{\\"code\\":\\"xxxxx\\",\\"expire_time\\":\\"1744371921000\\"}]},{\\"order_line_id\\":\\"1111112\\",\\"code_list\\":[{\\"code\\":\\"xxxxx\\",\\"expire_time\\":\\"1744371921000\\"},{\\"code\\":\\"xxxxx\\",\\"expire_time\\":\\"1744371921000\\"}]}],\\"order_id\\":\\"1111111\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "memo": "seller sendCode fail!",
 "error_code": "200",
 "is_success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
