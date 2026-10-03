# query the product inventory in multiple warehouse

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1805

## Overview

query the product inventory in multiple warehouse

- **Last modified**: 2025-04-02 20:14:25
- **Views**: 2661
- **Auth type**: 1
- **Path**: `aliexpress.solution.product.inventory.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | yes | product_id |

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
| `result.errorCode` | String | no | error code |
| `result.errorMessage` | String | no | error msg |
| `result.product` | Object | no | query product info |
| `result.product.product_id` | String | no | product id |
| `result.product.sku_list` | Object[] | no |  |
| `result.product.sku_list.stock_info` | Object[] | no | stock info |
| `result.product.sku_list.stock_info.warehouse_type` | String | no | warehouse_type |
| `result.product.sku_list.stock_info.warehouse_code` | String | no | warehouse_code |
| `result.product.sku_list.stock_info.warehouse_name` | String | no | warehouse_name |
| `result.product.sku_list.stock_info.sellable_quantity` | String | no | sellable_quantity |
| `result.product.sku_list.stock_info.can_saleable` | String | no | can_saleable |
| `result.product.sku_list.stock_info.can_decrease` | String | no | can_decrease |
| `result.product.sku_list.stock_info.can_edit` | String | no | can_edit |
| `result.product.sku_list.sku_id` | String | no | skuID |
| `result.product.sku_list.sku_code` | String | no | skuCode |
| `result.product.sku_list.sale_property` | Object[] | no | sale property |
| `result.product.sku_list.sale_property.value_name` | String | no | value_name |
| `result.product.sku_list.sale_property.sku_image` | String | no | sku_image |
| `result.product.sku_list.sale_property.property_id` | Number | no | property |
| `result.product.sku_list.sale_property.property_name` | String | no | property_name |
| `result.product.sku_list.sale_property.value_id` | Number | no | value_id |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.product.inventory.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051561043' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_id=12321312' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.product.inventory.query')
request.add_api_param('product_id', '12321312')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "product": {
 "sku_list": [
 {
 "stock_info": [
 {
 "warehouse_type": "dropshipping",
 "can_decrease": "true",
 "warehouse_name": "测试dropshipping仓",
 "warehouse_code": "dropshipping",
 "sellable_quantity": "100",
 "can_edit": "true",
 "can_saleable": "true"
 }
 ],
 "sku_id": "123213",
 "sku_code": "123",
 "sale_property": [
 {
 "sku_image": "https://ae-pic-a1.aliexpress-media.com/kf/S49e3cc9738a74c8c825ed579b7b18356J.jpg",
 "value_id": "193",
 "value_name": "black",
 "property_id": "14",
 "property_name": "color"
 }
 ]
 }
 ],
 "product_id": "123123"
 },
 "success": "true",
 "errorMessage": "query stock error,please retry",
 "errorCode": "700002"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
