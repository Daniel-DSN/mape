# Set ladder prices for wholesale goods

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1638

## Overview

Set ladder prices for wholesale goods

- **Last modified**: 2024-06-26 11:32:46
- **Views**: 1571
- **Auth type**: 1
- **Path**: `aliexpress.product.ladder.price.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | request |
| `param0.product_id` | Number | yes | product id |
| `param0.bulk_discount_array` | String | yes | ladder price JSON str |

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
| `result` | Object | yes | return Result |
| `result.ret` | Boolean | yes | is success |
| `result.error_code` | String | yes | error code |
| `result.data` | Object | yes | 返回值_ |
| `result.error_message` | String | yes | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.ladder.price.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051554104' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22bulk_discount_array%22%3A%22%5B%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%221%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%223%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%223%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%227%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%2210%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%2212%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%2250%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%2218%5C%5C%5C%22%7D%5D%22%2C%22product_id%22%3A%221005005544861105%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.ladder.price.update')
request.add_api_param('param0', '{\\"bulk_discount_array\\":\\"[{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"1\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"3\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"3\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"7\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"10\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"12\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"50\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"18\\\\\\\\\\\\\\"}]\\",\\"product_id\\":\\"1005005544861105\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "error_message": "商品id错误",
 "data": {},
 "error_code": "-1001"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `-1008` | productId is empty | 批发品ID为空 |
| `-1009` | ladderPriceJSONStr is empty | 阶梯价JSON串为空 |
| `-1010` | ladderPriceJSONStr format error | 阶梯价JSON串格式化错误 |
| `-1002` | At least first ladder | 阶梯价至少有2阶 |
| `-1003` | error first Stage Num | 阶梯价第一阶一件代发，数量需为1件 |
| `-1004` | error first Stage off error | 阶梯价折扣百分比格式错误(大于0小于100) |
| `-1005` | error Stage Num | 阶梯数量需要逐级递增 |
| `-1006` | error Stage off error | 阶梯价折扣百分比格式错误(大于0小于100) |
| `-1000` | none of products | 原商品ID不存在 |
| `-1013` | should be B product | 阶梯价设置必须为批发品 |
| `-1` | system error | 系统错误，请稍后重试 |
