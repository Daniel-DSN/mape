# Overseas managed store-Edit product SKU supply pri

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1636

## Overview

Overseas managed store-Edit product SKU supply price

- **Last modified**: 2024-06-25 13:52:18
- **Views**: 3250
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.prices.edit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |
| `sku_price_model_list` | Object[] | yes | Product sku supply price list |
| `sku_price_model_list.sku_id` | Number | yes | skuId |
| `sku_price_model_list.supply_price` | String | yes | sku supply price, must be set |
| `sku_price_model_list.dim_supply_price_list` | Object[] | no | List of country supply prices by destination. If the country supply price by destination is set when the product is shipped, the country supply price can be modified through this parameter. If the product is not set, the country supply price by destination cannot be added or modified through this interface |
| `sku_price_model_list.dim_supply_price_list.country_code` | String | yes | Country code, KR, ES, FR, IT, PL., DE, NL, etc. |
| `sku_price_model_list.dim_supply_price_list.country_supply_price` | String | yes | Supply price in corresponding country |
| `sku_price_model_list.dim_supply_price_list.country_goods_value` | String | no | Value of goods supplied by the destination country |
| `sku_price_model_list.dim_supply_price_list.country_logistic_value` | String | no | Logistics costs for goods supplied from different countries |
| `sku_price_model_list.glo_goods_value` | String | no | The value of the goods supplied by glo |
| `sku_price_model_list.glo_logistic_value` | String | no | Glo supply price and logistics fee |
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
| `product_id` | Number | yes | product id |
| `success` | String | yes | Successful or not, please note that a successful request will enter the review process, and the supply price will take effect only after the review is passed |
| `error_message` | String | yes | error message |
| `error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.prices.edit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051563783' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'sku_price_model_list=%5B%7B%22sku_id%22%3A%221233222211%22%2C%22supply_price%22%3A%2212.32%22%2C%22glo_goods_value%22%3A%2212.12%22%2C%22glo_logistic_value%22%3A%2213.22%22%2C%22dim_supply_price_list%22%3A%5B%7B%22country_code%22%3A%22ES%22%2C%22country_supply_price%22%3A%22233.2%22%2C%22country_logistic_value%22%3A%2212.12%22%2C%22country_goods_value%22%3A%221.22%22%7D%2C%7B%22country_code%22%3A%22ES%22%2C%22country_supply_price%22%3A%22233.2%22%2C%22country_logistic_value%22%3A%2212.12%22%2C%22country_goods_value%22%3A%221.22%22%7D%5D%7D%5D' \\
-d 'product_id=1005005080449315' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.prices.edit')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('sku_price_model_list', '[{\\"sku_id\\":\\"1233222211\\",\\"supply_price\\":\\"12.32\\",\\"glo_goods_value\\":\\"12.12\\",\\"glo_logistic_value\\":\\"13.22\\",\\"dim_supply_price_list\\":[{\\"country_code\\":\\"ES\\",\\"country_supply_price\\":\\"233.2\\",\\"country_logistic_value\\":\\"12.12\\",\\"country_goods_value\\":\\"1.22\\"},{\\"country_code\\":\\"ES\\",\\"country_supply_price\\":\\"233.2\\",\\"country_logistic_value\\":\\"12.12\\",\\"country_goods_value\\":\\"1.22\\"}]}]')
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
 "product_id": "1005005277927616",
 "error_code": "400001",
 "request_id": "0ba2887315178178017221014"
}
```
