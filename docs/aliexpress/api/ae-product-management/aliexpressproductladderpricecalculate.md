# Calculate wholesale discount SKU prices

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1641

## Overview

Calculate wholesale discount SKU prices

- **Last modified**: 2024-07-01 15:13:49
- **Views**: 3501
- **Auth type**: 1
- **Path**: `aliexpress.product.ladder.price.calculate`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | param |
| `param0.product_id` | Number | yes | Wholesale product ID |
| `param0.bulk_discount_array` | String | yes | Wholesale discount |
| `param0.country_code` | String | yes | country code |
| `param0.lang` | String | yes | lang |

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
| `result.ret` | Boolean | yes | success |
| `result.error_code` | String | yes | error code |
| `result.data` | Object | yes | sku prices |
| `result.error_message` | String | yes | 错误信息 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.ladder.price.calculate' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559030' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22country_code%22%3A%22US%22%2C%22bulk_discount_array%22%3A%22%5B%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%221%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%223%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%223%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%227%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%2210%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%2212%5C%5C%5C%22%7D%2C%7B%5C%5C%5C%22num%5C%5C%5C%22%3A%5C%5C%5C%2250%5C%5C%5C%22%2C%5C%5C%5C%22off%5C%5C%5C%22%3A%5C%5C%5C%2228%5C%5C%5C%22%7D%5D%22%2C%22product_id%22%3A%221005007257520343%22%2C%22lang%22%3A%22en_US%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.ladder.price.calculate')
request.add_api_param('param0', '{\\"country_code\\":\\"US\\",\\"bulk_discount_array\\":\\"[{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"1\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"3\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"3\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"7\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"10\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"12\\\\\\\\\\\\\\"},{\\\\\\\\\\\\\\"num\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"50\\\\\\\\\\\\\\",\\\\\\\\\\\\\\"off\\\\\\\\\\\\\\":\\\\\\\\\\\\\\"28\\\\\\\\\\\\\\"}]\\",\\"product_id\\":\\"1005007257520343\\",\\"lang\\":\\"en_US\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "error_message": "\\"system error\\"",
 "data": {
 "header": [
 {
 "label": "SKU",
 "key": "SKU"
 },
 {
 "label": "1",
 "key": "1"
 },
 {
 "label": "3",
 "key": "3"
 },
 {
 "label": "10",
 "key": "10"
 },
 {
 "label": "50",
 "key": "50"
 }
 ],
 "rows": [
 [
 "Size:10XL;",
 "$0.87",
 "$0.83",
 "$0.79",
 "$0.64"
 ]
 ]
 },
 "error_code": "\\"-1000\\""
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `1010` | ladderPriceJSONStr format error | 阶梯价JSON格式错误 |
| `-1` | system error | 系统错误请稍后重试 |
| `-1` | item error | 商品错误 |
| `-1` | none of price | 指定区域没有查到价格 |
