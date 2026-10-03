# local seller edit multi warehouse stock

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1804

## Overview

local seller edit multi warehouse stock

- **Last modified**: 2025-04-02 20:14:11
- **Views**: 1457
- **Auth type**: 1
- **Path**: `aliexpress.solution.product.multi.stock.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | yes | product id |
| `sku_list` | Object[] | yes | sku list |
| `sku_list.sku_id` | String | no | sku id |
| `sku_list.sku_code` | String | no | sku id |
| `sku_list.stock_info` | Object[] | yes | stock list |
| `sku_list.stock_info.sellable_quantity` | Number | yes | inventory quantity |
| `sku_list.stock_info.warehouse_code` | String | yes | warehouse code |
| `sku_list.stock_info.warehouse_name` | String | no | warehouse name |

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
| `result` | Object | no | result |
| `result.success` | String | no | call result |
| `result.product_id` | Number | no | product_id |
| `result.error_code` | String | no | error code |
| `result.error_mmessage` | String | no | error msg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.product.multi.stock.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051549972' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_id=123213' \\
-d 'sku_list=%5B%7B%22stock_info%22%3A%5B%7B%22warehouse_name%22%3A%22dropshipping%22%2C%22warehouse_code%22%3A%22123213%22%2C%22sellable_quantity%22%3A%2210%22%7D%2C%7B%22warehouse_name%22%3A%22dropshipping%22%2C%22warehouse_code%22%3A%22123213%22%2C%22sellable_quantity%22%3A%2210%22%7D%5D%2C%22sku_id%22%3A%22123213%22%2C%22sku_code%22%3A%22test%22%7D%5D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.product.multi.stock.update')
request.add_api_param('product_id', '123213')
request.add_api_param('sku_list', '[{\\"stock_info\\":[{\\"warehouse_name\\":\\"dropshipping\\",\\"warehouse_code\\":\\"123213\\",\\"sellable_quantity\\":\\"10\\"},{\\"warehouse_name\\":\\"dropshipping\\",\\"warehouse_code\\":\\"123213\\",\\"sellable_quantity\\":\\"10\\"}],\\"sku_id\\":\\"123213\\",\\"sku_code\\":\\"test\\"}]')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_mmessage": "product error",
 "success": "true",
 "product_id": "1232132",
 "error_code": "70001"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
