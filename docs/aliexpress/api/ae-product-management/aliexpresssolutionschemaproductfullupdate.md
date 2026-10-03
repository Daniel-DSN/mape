# aliexpress.solution.schema.product.full.update

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 761

## Overview

Schema interface for product full update. QPS(Invoke per second) for this API is limited to 100 for each appkey and 50 for each seller.

- **Last modified**: 2022-04-12 10:40:06
- **Views**: 3698
- **Auth type**: 1
- **Path**: `aliexpress.solution.schema.product.full.update`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `schema_full_update_request` | String | yes | Product full update request. To learn how to generate the content, please refer to https://developers.aliexpress.com/en/doc.htm?docId=109760&docType=1. Be aware that the aliexpress_product_id field should be replaced by the product ID belonged to the seller. |
| `developer_features` | String | no | More information of the request. |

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
| `product_id` | Number | no | Product id that has been updated. |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.schema.product.full.update' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051550893' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'schema_full_update_request=%7B%22category_id%22%3A200000346%2C%22title_multi_language_list%22%3A%5B%7B%22locale%22%3A%22es_ES%22%2C%22title%22%3A%22test%22%7D%5D%2C%22description_multi_language_list%22%3A%5B%7B%22locale%22%3A%22es_ES%22%2C%22module_list%22%3A%5B%7B%22type%22%3A%22html%22%2C%22html%22%3A%7B%22content%22%3A%22test%22%7D%7D%5D%7D%5D%2C%22locale%22%3A%22es_ES%22%2C%22product_units_type%22%3A%22100000000%22%2C%22image_url_list%22%3A%5B%22https%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg%22%5D%2C%22category_attributes%22%3A%7B%22Brand+Name%22%3A%7B%22value%22%3A%22200010868%22%7D%2C%22Material%22%3A%7B%22value%22%3A%5B%2247%22%2C%2249%22%5D%7D%2C%22Clothing+Length%22%3A%7B%22value%22%3A%221876%22%7D%7D%2C%22sku_info_list%22%3A%5B%7B%22sku_code%22%3A%22234%22%2C%22inventory%22%3A234%2C%22price%22%3A23%2C%22discount_price%22%3A12%2C%22sku_attributes%22%3A%7B%22Size%22%3A%7B%22value%22%3A%22200000989%22%7D%2C%22Color%22%3A%7B%22alias%22%3A%2232%22%2C%22sku_image_url%22%3A%22https%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg%22%2C%22value%22%3A%22771%22%7D%7D%7D%5D%2C%22inventory_deduction_strategy%22%3A%22place_order_withhold%22%2C%22package_weight%22%3A234%2C%22package_length%22%3A234%2C%22package_height%22%3A234%2C%22package_width%22%3A234%2C%22shipping_preparation_time%22%3A3%2C%22shipping_template_id%22%3A%221000%22%2C%22service_template_id%22%3A%220%22%2C%22aliexpress_product_id%22%3A32985684727%7D' \\
-d 'developer_features=%7B%22source%22%3A%22Lengow%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.schema.product.full.update')
request.add_api_param('schema_full_update_request', '{\\"category_id\\":200000346,\\"title_multi_language_list\\":[{\\"locale\\":\\"es_ES\\",\\"title\\":\\"test\\"}],\\"description_multi_language_list\\":[{\\"locale\\":\\"es_ES\\",\\"module_list\\":[{\\"type\\":\\"html\\",\\"html\\":{\\"content\\":\\"test\\"}}]}],\\"locale\\":\\"es_ES\\",\\"product_units_type\\":\\"100000000\\",\\"image_url_list\\":[\\"https://ae01.alicdn.com/kf/HTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg\\"],\\"category_attributes\\":{\\"Brand Name\\":{\\"value\\":\\"200010868\\"},\\"Material\\":{\\"value\\":[\\"47\\",\\"49\\"]},\\"Clothing Length\\":{\\"value\\":\\"1876\\"}},\\"sku_info_list\\":[{\\"sku_code\\":\\"234\\",\\"inventory\\":234,\\"price\\":23,\\"discount_price\\":12,\\"sku_attributes\\":{\\"Size\\":{\\"value\\":\\"200000989\\"},\\"Color\\":{\\"alias\\":\\"32\\",\\"sku_image_url\\":\\"https://ae01.alicdn.com/kf/HTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg\\",\\"value\\":\\"771\\"}}}],\\"inventory_deduction_strategy\\":\\"place_order_withhold\\",\\"package_weight\\":234,\\"package_length\\":234,\\"package_height\\":234,\\"package_width\\":234,\\"shipping_preparation_time\\":3,\\"shipping_template_id\\":\\"1000\\",\\"service_template_id\\":\\"0\\",\\"aliexpress_product_id\\":32985684727}')
request.add_api_param('developer_features', '{\\"source\\":\\"Lengow\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "product_id": "32985684727",
 "request_id": "0ba2887315178178017221014"
}
```
