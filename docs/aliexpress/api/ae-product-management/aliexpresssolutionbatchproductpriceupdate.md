# Batch product price update

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 768

## Overview

Batch product price update operation for oversea sellers

- **Last modified**: 2022-04-12 10:40:15
- **Views**: 14118
- **Auth type**: 1
- **Path**: `aliexpress.solution.batch.product.price.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `mutiple_product_update_list` | Object[] | yes | The product list, in which the price needs to be updated. Maximum length:20 |
| `mutiple_product_update_list.product_id` | Number | yes | product id |
| `mutiple_product_update_list.multiple_sku_update_list` | Object[] | yes | The sku list, in which the inventory needs to be updated within the same product id |
| `mutiple_product_update_list.multiple_sku_update_list.discount_price` | String | no | discount_price of an sku. If not set, the discount_price will be erased. |
| `mutiple_product_update_list.multiple_sku_update_list.price` | String | yes | price of an sku |
| `mutiple_product_update_list.multiple_sku_update_list.sku_code` | String | yes | sku code |
| `mutiple_product_update_list.multi_country_price_configuration` | Object | no | multi country price configuration |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list` | Object[] | no | Price list for different countries |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list.sku_price_by_country_list` | Object[] | no | Sku price list under the same ship_to_country |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list.sku_price_by_country_list.sku_code` | String | no | sku_code, must existed in multiple_sku_update_list |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list.sku_price_by_country_list.price` | String | no | Value of price configuration. If the price of a specific country is set, it must be greater than or equal to 70% of the original sku price in multiple_sku_update_list |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list.sku_price_by_country_list.discount_price` | String | no | Value of discount_price for each country |
| `mutiple_product_update_list.multi_country_price_configuration.country_price_list.ship_to_country` | String | no | Currently supporting RU US CA ES FR UK NL IL BR CL AU UA BY JP TH SG KR ID MY PH VN IT DE SA AE PL TR |
| `mutiple_product_update_list.multi_country_price_configuration.price_type` | String | no | Currently supporting only absolute. Please test carefully before uploading products. |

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
| `update_failed_list.product_id` | Number | no | product oid |
| `update_successful_list` | Object[] | no | update successful list |
| `update_successful_list.product_id` | Number | no | product id |
| `update_success` | Boolean | no | Indicates the update result is successful or not. Only all the products in mutiple_product_update_list have been updated successfully will make the success to be true, otherwise false. |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.batch.product.price.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559439' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'mutiple_product_update_list=%5B%7B%22product_id%22%3A%221000005237852%22%2C%22multi_country_price_configuration%22%3A%7B%22price_type%22%3A%22absolute%22%2C%22country_price_list%22%3A%5B%7B%22sku_price_by_country_list%22%3A%5B%7B%22price%22%3A%2215%22%2C%22discount_price%22%3A%2213.99%22%2C%22sku_code%22%3A%22abc123%22%7D%2C%7B%22price%22%3A%2215%22%2C%22discount_price%22%3A%2213.99%22%2C%22sku_code%22%3A%22abc123%22%7D%5D%2C%22ship_to_country%22%3A%22FR%22%7D%2C%7B%22sku_price_by_country_list%22%3A%5B%7B%22price%22%3A%2215%22%2C%22discount_price%22%3A%2213.99%22%2C%22sku_code%22%3A%22abc123%22%7D%2C%7B%22price%22%3A%2215%22%2C%22discount_price%22%3A%2213.99%22%2C%22sku_code%22%3A%22abc123%22%7D%5D%2C%22ship_to_country%22%3A%22FR%22%7D%5D%7D%2C%22multiple_sku_update_list%22%3A%5B%7B%22discount_price%22%3A%2214.99%22%2C%22price%22%3A%2219.99%22%2C%22sku_code%22%3A%22123abc%22%7D%2C%7B%22discount_price%22%3A%2214.99%22%2C%22price%22%3A%2219.99%22%2C%22sku_code%22%3A%22123abc%22%7D%5D%7D%5D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.batch.product.price.update')
request.add_api_param('mutiple_product_update_list', '[{\\"product_id\\":\\"1000005237852\\",\\"multi_country_price_configuration\\":{\\"price_type\\":\\"absolute\\",\\"country_price_list\\":[{\\"sku_price_by_country_list\\":[{\\"price\\":\\"15\\",\\"discount_price\\":\\"13.99\\",\\"sku_code\\":\\"abc123\\"},{\\"price\\":\\"15\\",\\"discount_price\\":\\"13.99\\",\\"sku_code\\":\\"abc123\\"}],\\"ship_to_country\\":\\"FR\\"},{\\"sku_price_by_country_list\\":[{\\"price\\":\\"15\\",\\"discount_price\\":\\"13.99\\",\\"sku_code\\":\\"abc123\\"},{\\"price\\":\\"15\\",\\"discount_price\\":\\"13.99\\",\\"sku_code\\":\\"abc123\\"}],\\"ship_to_country\\":\\"FR\\"}]},\\"multiple_sku_update_list\\":[{\\"discount_price\\":\\"14.99\\",\\"price\\":\\"19.99\\",\\"sku_code\\":\\"123abc\\"},{\\"discount_price\\":\\"14.99\\",\\"price\\":\\"19.99\\",\\"sku_code\\":\\"123abc\\"}]}]')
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
