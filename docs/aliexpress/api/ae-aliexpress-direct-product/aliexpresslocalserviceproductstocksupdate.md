# Overseas managed product inventory editor

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1632

## Overview

Overseas managed product inventory editor

- **Last modified**: 2024-06-25 13:52:15
- **Views**: 7429
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.stocks.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |
| `product_sku_stock_list` | Object[] | yes | Product sku inventory list |
| `product_sku_stock_list.sku_warehouse_stock_list` | Object[] | yes | sku different warehouse corresponding inventory list |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_type` | String | yes | Warehouse type. Only warehouses with type = dropshipping can edit inventory. |
| `product_sku_stock_list.sku_warehouse_stock_list.sellable_quantity` | Number | yes | Stock quantity |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_code` | String | yes | Warehouse code dropshipping warehouse can edit inventory |
| `product_sku_stock_list.sku_id` | Number | yes | sku unique identifier, which can be obtained through this interface: aliexpress.local.service.products.list |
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
| `product_sku_stock_list` | Object[] | yes | sku list |
| `product_sku_stock_list.sku_warehouse_stock_list` | Object[] | yes | Single sku warehouse list |
| `product_sku_stock_list.sku_warehouse_stock_list.success` | Boolean | yes | Is it successful in a single warehouse with a single sku? |
| `product_sku_stock_list.sku_warehouse_stock_list.error_message` | String | yes | Error description of inventory update under specific warehouse |
| `product_sku_stock_list.sku_warehouse_stock_list.error_code` | String | yes | Error code for inventory update under specific warehouse |
| `product_sku_stock_list.sku_warehouse_stock_list.warehouse_code` | String | yes | Warehouse Code |
| `product_sku_stock_list.sku_id` | String | yes | sku id |
| `product_id` | Number | yes | product id |
| `success` | String | yes | True when all warehouse stocks are updated successfully. Other cases indicate partial failure. Developers need to parse sku_warehouse_stock_list to obtain the specific list of successful and failed warehouses and the reasons. |
| `error_message` | String | yes | error message |
| `error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.stocks.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051562702' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'product_sku_stock_list=%5B%7B%22sku_warehouse_stock_list%22%3A%5B%7B%22warehouse_type%22%3A%22dropshipping%22%2C%22warehouse_code%22%3A%22dropshipping%22%2C%22sellable_quantity%22%3A%22100%22%7D%2C%7B%22warehouse_type%22%3A%22dropshipping%22%2C%22warehouse_code%22%3A%22dropshipping%22%2C%22sellable_quantity%22%3A%22100%22%7D%5D%2C%22sku_id%22%3A%2212000031565399476%22%7D%5D' \\
-d 'product_id=1005005080449315' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.stocks.update')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('product_sku_stock_list', '[{\\"sku_warehouse_stock_list\\":[{\\"warehouse_type\\":\\"dropshipping\\",\\"warehouse_code\\":\\"dropshipping\\",\\"sellable_quantity\\":\\"100\\"},{\\"warehouse_type\\":\\"dropshipping\\",\\"warehouse_code\\":\\"dropshipping\\",\\"sellable_quantity\\":\\"100\\"}],\\"sku_id\\":\\"12000031565399476\\"}]')
request.add_api_param('product_id', '1005005080449315')
request.add_api_param('channel', 'AE_GLOBAL')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "error_message": "system ERROR",
 "code": "0",
 "success": "true",
 "product_sku_stock_list": [
 {
 "sku_warehouse_stock_list": [
 {
 "error_message": "Product is in promotion. Stock could not be reduced",
 "success": "false",
 "warehouse_code": "dropshipping",
 "error_code": "200016"
 }
 ],
 "sku_id": "12000032460333299"
 }
 ],
 "product_id": "1005005277927616",
 "error_code": "400001",
 "request_id": "0ba2887315178178017221014"
}
```
