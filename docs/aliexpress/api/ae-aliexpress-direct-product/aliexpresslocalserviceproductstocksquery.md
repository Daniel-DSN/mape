# Overseas managed product inventory query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1631

## Overview

Overseas managed product inventory query

- **Last modified**: 2024-06-25 13:52:14
- **Views**: 5213
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.stocks.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = ONE_STOP_SERVICE |
| `product_id` | Number | yes | Product ID |
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |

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
| `product_sku_stock_list` | Object[] | yes | Product sku inventory list |
| `product_sku_stock_list.sku_warehouse_stock_list` | Object[] | yes | sku different warehouse corresponding inventory list |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_type` | String | yes | Warehouse type, only warehouses with type = dropshipping can edit inventory |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_name` | String | yes | warehouse name |
| `product_sku_stock_list.sku_warehouse_stock_list.sellable_quantity` | Number | yes | stock |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_code` | String | yes | Warehouse Code |
| `product_sku_stock_list.sku_warehouse_stock_list.can_change_quantity` | Boolean | no | Whether the seller can edit the inventory. true for yes, false for no |
| `product_sku_stock_list.sku_warehouse_stock_list.can_increase_quantity` | Boolean | no | Can inventory be increased |
| `product_sku_stock_list.sku_warehouse_stock_list.can_decrease_quantity` | Boolean | no | Can inventory be reduced |
| `product_sku_stock_list.sku_id` | Number | yes | sku unique identifier |
| `success` | Boolean | yes | Request result: success, failure |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.stocks.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051563417' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'product_id=1005005080449184' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.stocks.query')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('product_id', '1005005080449184')
request.add_api_param('channel', 'AE_GLOBAL')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "product_sku_stock_list": [
 {
 "sku_warehouse_stock_list": [
 {
 "warehouse_type": "dropshipping",
 "warehouse_name": "dropshipping",
 "warehouse_code": "dropshipping",
 "can_decrease_quantity": "true",
 "can_increase_quantity": "true",
 "sellable_quantity": "0",
 "can_change_quantity": "true"
 }
 ],
 "sku_id": "12000031565399476"
 }
 ],
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `100043` | 传入的 product_id 查询不到对应商品，商品不存在或 ID 无效 | 1. Verify that product_id is a valid product ID owned by the currently authorized seller account - do not pass a SKU ID, a product ID from another channel, or the ID of a deleted product. Retrieve valid product IDs from the product list query API first, then use them in this API. 2. Do not retry with the same parameters when 100043 is returned; repeated calls will keep failing and consume your quota. Correct the product_id before sending a new request. |
