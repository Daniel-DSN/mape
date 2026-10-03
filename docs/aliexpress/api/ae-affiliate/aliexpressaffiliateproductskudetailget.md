# Get SKU Product Detail Info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 1795

## Overview

Get all the SKU information of the product, including price, specifications, delivery info, etc.

- **Last modified**: 2025-03-06 15:43:03
- **Views**: 19854
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.product.sku.detail.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ship_to_country` | String | yes | The Ship to country. Filter products that can be sent to that country |
| `product_id` | String | yes | Product ID |
| `target_currency` | String | yes | The target currency: USD, GBP, CAD, EUR, UAH, MXN, TRY, BRL, AUD, INR, JPY, IDR, SEK, KRW, ILS, THB, CLP, VND |
| `target_language` | String | yes | target language: EN,PT,ES,FR,ID,IT,TH,JA,AR,VI,TR,DE,HE,KO,NL,PL,MX,CL,IN |
| `need_deliver_info` | String | no | Yes / No. No by default. If delivery information is needed, the query speed will be appropriately slowed down. |
| `sku_ids` | String | no | The SKU IDs are optional, separated by comma. If not provided, the query will return all SKU information under the product ID (limited to a maximum of 20 SKUs). |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `result` | Object | yes | result |
| `result.result` | Object | yes | result |
| `result.result.ae_item_info` | Object | yes | Attribute information |
| `result.result.ae_item_info.order_number` | String | yes | Number of sales |
| `result.result.ae_item_info.image_white` | String | yes | White-background image link |
| `result.result.ae_item_info.product_id` | String | yes | Product ID |
| `result.result.ae_item_info.display_category_name_l3` | String | yes | Level 3 display category name |
| `result.result.ae_item_info.display_category_name_l1` | String | yes | Level 1 display category name |
| `result.result.ae_item_info.display_category_name_l2` | String | yes | Level 2 display category name |
| `result.result.ae_item_info.product_score` | String | yes | Score of the product |
| `result.result.ae_item_info.title` | String | yes | product title in target language |
| `result.result.ae_item_info.original_link` | String | yes | Original item link without tracking parameters |
| `result.result.ae_item_info.product_category` | String | yes | Product category |
| `result.result.ae_item_info.image_link` | String | yes | Image link of the product |
| `result.result.ae_item_info.en_title` | String | yes | product title in English |
| `result.result.ae_item_info.display_category_id_l3` | Number | yes | Level 3 display category ID |
| `result.result.ae_item_info.additional_image_links` | String[] | yes | Additional image links |
| `result.result.ae_item_info.review_number` | String | yes | Number of reviews |
| `result.result.ae_item_info.display_category_id_l2` | Number | yes | Level 2 display category ID |
| `result.result.ae_item_info.display_category_id_l1` | Number | yes | Level 1 display category ID |
| `result.result.ae_item_info.brand` | String | yes | Brand of the product |
| `result.result.ae_item_info.age_group` | String | no | Applicable age group |
| `result.result.ae_item_info.gender` | String | no | Applicable gender |
| `result.result.ae_item_info.condition` | String | no | Condition of the product (New/Used) |
| `result.result.ae_item_info.store_name` | String | no | Name of the store |
| `result.result.ae_item_info.display_category_id_l4` | Number | no | Level 4 display category ID |
| `result.result.ae_item_info.display_category_name_l4` | String | no | Level 4 display category name |
| `result.result.ae_item_sku_info` | Object[] | yes | SKU information |
| `result.result.ae_item_sku_info.discount_rate` | String | yes | Discount rate applied to the product |
| `result.result.ae_item_sku_info.link` | String | yes | Promotional link |
| `result.result.ae_item_sku_info.shipping_fees` | String | yes | The shipping cost of the product |
| `result.result.ae_item_sku_info.color` | String | yes | Color of the product |
| `result.result.ae_item_sku_info.max_delivery_days` | String | yes | The maximum estimated number of days for delivery |
| `result.result.ae_item_sku_info.price_with_tax` | String | yes | Original price of the product including tax |
| `result.result.ae_item_sku_info.min_delivery_days` | String | yes | The minimum estimated number of days for delivery |
| `result.result.ae_item_sku_info.ship_from_country` | String | yes | The country from which the product is shipped |
| `result.result.ae_item_sku_info.sale_price_with_tax` | String | yes | Sale price of the product including tax |
| `result.result.ae_item_sku_info.tax_rate` | String | yes | Tax rate applicable to the product |
| `result.result.ae_item_sku_info.sku_image_link` | String | yes | Image link for the SKU |
| `result.result.ae_item_sku_info.size` | String | yes | Size of the product |
| `result.result.ae_item_sku_info.delivery_days` | String | yes | The estimated number of days for delivery |
| `result.result.ae_item_sku_info.currency` | String | yes | Currency of the target country |
| `result.result.ae_item_sku_info.sku_id` | Number | yes | SKU ID |
| `result.result.ae_item_sku_info.ean_code` | String | no | European Article Number code |
| `result.result.ae_item_sku_info.sku_properties` | String | no | Attribute information |
| `result.code` | Number | yes | code |
| `result.success` | Boolean | yes | Is Success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.product.sku.detail.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051537737' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ship_to_country=CN' \\
-d 'product_id=1005007588427363' \\
-d 'target_currency=USD' \\
-d 'target_language=EN' \\
-d 'need_deliver_info=No' \\
-d 'sku_ids=12000041407359776%2C12000041669723427' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.product.sku.detail.get')
request.add_api_param('ship_to_country', 'CN')
request.add_api_param('product_id', '1005007588427363')
request.add_api_param('target_currency', 'USD')
request.add_api_param('target_language', 'EN')
request.add_api_param('need_deliver_info', 'No')
request.add_api_param('sku_ids', '12000041407359776,12000041669723427')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "result": {
 "ae_item_info": {
 "additional_image_links": [],
 "display_category_id_l1": "200000345",
 "display_category_id_l3": "201303101",
 "image_link": "https://ae-pic-a1.aliexpress-media.com/kf/xxx.jpg",
 "display_category_id_l2": "201303001",
 "gender": "MEN",
 "original_link": "https://de.aliexpress.com/item/1005004757833857.html",
 "age_group": "18 +",
 "order_number": "130",
 "image_white": "https://ae-pic-a1.aliexpress-media.com/kf/xxx.jpg",
 "title": "Heiße Verkäufe Fliege Rüschen Tops Blusas 2024 süße süße Mädchen schicke Korea Mode Kleidung feste Baumwolle mischt Frauen hemden Blusen",
 "display_category_id_l4": "200000346",
 "display_category_name_l1": "frauen Kleidung",
 "display_category_name_l2": "Frauen Tops",
 "condition": "New",
 "display_category_name_l3": "Frauen Hemd",
 "en_title": "Hot Sales Bow Tie Ruffles Tops Blusas 2024 Cute Sweet Girls Chic Korea Fashion Clothes Solid Cotton Blends Women Shirts Blouses",
 "product_id": "1005004757833857",
 "product_score": "5.0",
 "store_name": "1",
 "display_category_name_l4": "Frauen Tops",
 "review_number": "2",
 "brand": "FLHJLWOC",
 "product_category": "frauen Kleidung,Frauen Tops,Frauen Hemd"
 },
 "ae_item_sku_info": [
 {
 "shipping_fees": "20.03",
 "color": "WHITE",
 "link": "https://de.aliexpress.com/item/1005004757833857.html",
 "price_with_tax": "22.32",
 "delivery_days": "5",
 "sku_id": "12000030358585276",
 "max_delivery_days": "7",
 "ean_code": "111111111",
 "discount_rate": "22",
 "tax_rate": "0.190000",
 "sku_image_link": "https://ae-pic-a1.aliexpress-media.com/kf/xxx.jpg",
 "sale_price_with_tax": "17.19",
 "size": "S",
 "sku_properties": "[{\\"Color\\": \\"WHITE\\"}, {\\"ROM\\": \\"128G\\"}, {\\"RAM\\": \\"8g\\"}]",
 "currency": "EUR",
 "ship_from_country": "CN",
 "min_delivery_days": "3"
 }
 ]
 },
 "code": "200",
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `405` | No query results were found for the input parameter | Please adjust query parameters |
