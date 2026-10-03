# aliexpress.solution.feed.submit

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 765

## Overview

API for merchants to submit feed data. Please note for each seller, the recommended number of feeds submitted for each operation_type every 24 hours should be lee than 150, otherwise significant delay might be encountered for processing the feed.

- **Last modified**: 2022-04-12 10:40:11
- **Views**: 1979
- **Auth type**: 1
- **Path**: `aliexpress.solution.feed.submit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `operation_type` | String | yes | Currently support 4 types of feeds:PRODUCT_CREATE,PRODUCT_FULL_UPDATE,PRODUCT_STOCKS_UPDATE,PRODUCT_PRICES_UPDATE |
| `item_list` | Object[] | yes | item list, maximum size: 2000. |
| `item_list.item_content` | String | yes | Content of each item, which follows different format according to different feed type. |
| `item_list.item_content_id` | String | yes | The id of the item_content, which could be defined by the seller. item_content_id should be unique among all the items in item_list.This field also appears in the API:aliexpress.solution.feed.query, which is regarding the convenience for the sellers to match the item_execuation_result with the item_content. |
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
| `job_id` | Number | no | job id,which is for querying the job response later. |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.feed.submit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559032' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'operation_type=PRODUCT_CREATE' \\
-d 'item_list=%5B%7B%22item_content_id%22%3A%22A00000000Y1%22%2C%22item_content%22%3A%22%7B%5C%22category_id%5C%22%3A200000346%2C%5C%22title_multi_language_list%5C%22%3A%5B%7B%5C%22locale%5C%22%3A%5C%22es_ES%5C%22%2C%5C%22title%5C%22%3A%5C%22test%5C%22%7D%5D%2C%5C%22description_multi_language_list%5C%22%3A%5B%7B%5C%22locale%5C%22%3A%5C%22es_ES%5C%22%2C%5C%22module_list%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22html%5C%22%2C%5C%22html%5C%22%3A%7B%5C%22content%5C%22%3A%5C%22test%5C%22%7D%7D%5D%7D%5D%2C%5C%22locale%5C%22%3A%5C%22es_ES%5C%22%2C%5C%22product_units_type%5C%22%3A%5C%22100000000%5C%22%2C%5C%22image_url_list%5C%22%3A%5B%5C%22https%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg%5C%22%5D%2C%5C%22category_attributes%5C%22%3A%7B%5C%22Brand+Name%5C%22%3A%7B%5C%22value%5C%22%3A%5C%22200010868%5C%22%7D%2C%5C%22Material%5C%22%3A%7B%5C%22value%5C%22%3A%5B%5C%2247%5C%22%2C%5C%2249%5C%22%5D%7D%2C%5C%22Clothing+Length%5C%22%3A%7B%5C%22value%5C%22%3A%5C%221876%5C%22%7D%7D%2C%5C%22sku_info_list%5C%22%3A%5B%7B%5C%22sku_code%5C%22%3A%5C%22234%5C%22%2C%5C%22inventory%5C%22%3A234%2C%5C%22price%5C%22%3A23%2C%5C%22discount_price%5C%22%3A12%2C%5C%22sku_attributes%5C%22%3A%7B%5C%22Size%5C%22%3A%7B%5C%22value%5C%22%3A%5C%22200000989%5C%22%7D%2C%5C%22Color%5C%22%3A%7B%5C%22alias%5C%22%3A%5C%2232%5C%22%2C%5C%22sku_image_url%5C%22%3A%5C%22https%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg%5C%22%2C%5C%22value%5C%22%3A%5C%22771%5C%22%7D%7D%7D%5D%2C%5C%22inventory_deduction_strategy%5C%22%3A%5C%22place_order_withhold%5C%22%2C%5C%22package_weight%5C%22%3A234%2C%5C%22package_length%5C%22%3A234%2C%5C%22package_height%5C%22%3A234%2C%5C%22package_width%5C%22%3A234%2C%5C%22shipping_preparation_time%5C%22%3A3%2C%5C%22shipping_template_id%5C%22%3A%5C%221000%5C%22%2C%5C%22service_template_id%5C%22%3A%5C%220%5C%22%7D%22%7D%5D' \\
-d 'developer_features=%7B%22source%22%3A%22Lengow%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.feed.submit')
request.add_api_param('operation_type', 'PRODUCT_CREATE')
request.add_api_param('item_list', '[{\\"item_content_id\\":\\"A00000000Y1\\",\\"item_content\\":\\"{\\\\\\"category_id\\\\\\":200000346,\\\\\\"title_multi_language_list\\\\\\":[{\\\\\\"locale\\\\\\":\\\\\\"es_ES\\\\\\",\\\\\\"title\\\\\\":\\\\\\"test\\\\\\"}],\\\\\\"description_multi_language_list\\\\\\":[{\\\\\\"locale\\\\\\":\\\\\\"es_ES\\\\\\",\\\\\\"module_list\\\\\\":[{\\\\\\"type\\\\\\":\\\\\\"html\\\\\\",\\\\\\"html\\\\\\":{\\\\\\"content\\\\\\":\\\\\\"test\\\\\\"}}]}],\\\\\\"locale\\\\\\":\\\\\\"es_ES\\\\\\",\\\\\\"product_units_type\\\\\\":\\\\\\"100000000\\\\\\",\\\\\\"image_url_list\\\\\\":[\\\\\\"https://ae01.alicdn.com/kf/HTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg\\\\\\"],\\\\\\"category_attributes\\\\\\":{\\\\\\"Brand Name\\\\\\":{\\\\\\"value\\\\\\":\\\\\\"200010868\\\\\\"},\\\\\\"Material\\\\\\":{\\\\\\"value\\\\\\":[\\\\\\"47\\\\\\",\\\\\\"49\\\\\\"]},\\\\\\"Clothing Length\\\\\\":{\\\\\\"value\\\\\\":\\\\\\"1876\\\\\\"}},\\\\\\"sku_info_list\\\\\\":[{\\\\\\"sku_code\\\\\\":\\\\\\"234\\\\\\",\\\\\\"inventory\\\\\\":234,\\\\\\"price\\\\\\":23,\\\\\\"discount_price\\\\\\":12,\\\\\\"sku_attributes\\\\\\":{\\\\\\"Size\\\\\\":{\\\\\\"value\\\\\\":\\\\\\"200000989\\\\\\"},\\\\\\"Color\\\\\\":{\\\\\\"alias\\\\\\":\\\\\\"32\\\\\\",\\\\\\"sku_image_url\\\\\\":\\\\\\"https://ae01.alicdn.com/kf/HTB1TZJRVkvoK1RjSZFwq6AiCFXa0.jpg_350x350.jpg\\\\\\",\\\\\\"value\\\\\\":\\\\\\"771\\\\\\"}}}],\\\\\\"inventory_deduction_strategy\\\\\\":\\\\\\"place_order_withhold\\\\\\",\\\\\\"package_weight\\\\\\":234,\\\\\\"package_length\\\\\\":234,\\\\\\"package_height\\\\\\":234,\\\\\\"package_width\\\\\\":234,\\\\\\"shipping_preparation_time\\\\\\":3,\\\\\\"shipping_template_id\\\\\\":\\\\\\"1000\\\\\\",\\\\\\"service_template_id\\\\\\":\\\\\\"0\\\\\\"}\\"}]')
request.add_api_param('developer_features', '{\\"source\\":\\"Lengow\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "job_id": "200000000060024475",
 "request_id": "0ba2887315178178017221014"
}
```
