# semiChoice switch shipping mode

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 1621

## Overview

semiChoice switch shipping mode

- **Last modified**: 2024-05-17 15:31:14
- **Views**: 3595
- **Auth type**: 1
- **Path**: `aliexpress.trade.redefining.confirmshippingmode`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `order_id` | Number | yes | orderId |
| `shipping_mode` | String | yes | shippingMode SELF_SHIPPING：self shipping；SEMI_SHIPPING：semi shipping； |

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
| `is_success` | String | no | isSuccess，true or false |
| `error_code` | Number | no | 错误码：200其他错误；300未知异常；310当前订单不支持切发货模式；320当前只能选择自发货模式；330超税订单只能选择自发货 |
| `memo` | String | no | errorMsg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.redefining.confirmshippingmode' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051573084' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'order_id=12345' \\
-d 'shipping_mode=SELF_SHIPPING' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.redefining.confirmshippingmode')
request.add_api_param('order_id', '12345')
request.add_api_param('shipping_mode', 'SELF_SHIPPING')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "memo": "confirm shipping mode fail!",
 "error_code": "200",
 "is_success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
