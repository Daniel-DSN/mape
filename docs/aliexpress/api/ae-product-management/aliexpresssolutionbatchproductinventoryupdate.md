# aliexpress.solution.batch.product.inventory.update

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 769

## Overview

batch product inventory update API for oversea sellers. Sellers could update multiple skus among multiple products in a single call. Maximum 20 products could be updated at the same time and maximum 200 skus could be updated within one product.

- **Last modified**: 2022-04-12 10:40:16
- **Views**: 3484
- **Auth type**: 1
- **Path**: `aliexpress.solution.batch.product.inventory.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `mutiple_product_update_list` | Object[] | yes | The product list, in which the inventory needs to be updated. Maximum 20 products. |
| `mutiple_product_update_list.product_id` | Number | yes | product id |
| `mutiple_product_update_list.multiple_sku_update_list` | Object[] | yes | The sku list, in which the inventory needs to be updated within the same product id. Maximum 200 skus. |
| `mutiple_product_update_list.multiple_sku_update_list.sku_code` | String | yes | sku code |
| `mutiple_product_update_list.multiple_sku_update_list.inventory` | Number | yes | inventory |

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
| `update_error_code` | String | no | When success equals false, indicating the error code |
| `update_error_message` | String | no | When success equals false, indicating the error message |
| `update_failed_list` | Object[] | no | update failed list |
| `update_failed_list.error_code` | String | no | error code |
| `update_failed_list.error_message` | String | no | error message |
| `update_failed_list.product_id` | Number | no | product id |
| `update_successful_list` | Object[] | no | update succesful list |
| `update_successful_list.product_id` | Number | no | product id |
| `update_success` | Boolean | no | Indicates the update result is successful or not. Only all the products in mutiple_product_update_list have been updated successfully will make the success to be true, otherwise false. |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.batch.product.inventory.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051549585' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'mutiple_product_update_list=%5B%7B%22product_id%22%3A%221000005237852%22%2C%22multiple_sku_update_list%22%3A%5B%7B%22inventory%22%3A%2299%22%2C%22sku_code%22%3A%22123abc%22%7D%2C%7B%22inventory%22%3A%2299%22%2C%22sku_code%22%3A%22123abc%22%7D%5D%7D%5D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.batch.product.inventory.update')
request.add_api_param('mutiple_product_update_list', '[{\\"product_id\\":\\"1000005237852\\",\\"multiple_sku_update_list\\":[{\\"inventory\\":\\"99\\",\\"sku_code\\":\\"123abc\\"},{\\"inventory\\":\\"99\\",\\"sku_code\\":\\"123abc\\"}]}]')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "update_successful_list": [
 {}
 ],
 "code": "0",
 "update_failed_list": [
 {}
 ],
 "request_id": "0ba2887315178178017221014"
}
```
