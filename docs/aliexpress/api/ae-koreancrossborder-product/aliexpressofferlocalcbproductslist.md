# AE - LocalCrossborder-Product list query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1796

## Overview

AE - LocalCrossborder-Product list query

- **Last modified**: 2025-03-07 17:08:44
- **Views**: 1797
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.products.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | seller id. refer to global.seller.relation.query#channel_seller_id find record(s) whose business_type = LOCAL_SERVICE |
| `channel` | String | yes | refer to global.seller.relation.query |
| `page_size` | Number | yes | page size |
| `search_condition_do` | Object | yes | query condition object |
| `search_condition_do.update_before` | String | no | update before case：2022-07-14 16:41:00 |
| `search_condition_do.create_before` | String | no | create before case：2022-07-14 16:41:00 |
| `search_condition_do.product_id` | Number | no | product id |
| `search_condition_do.create_after` | String | no | create after case：2022-07-14 16:41:00 |
| `search_condition_do.update_after` | String | no | update after case：2022-07-14 16:41:00 |
| `search_condition_do.manufacturer_id` | Number | no | manufacturer_id -2 for un-bind |
| `search_condition_do.product_status` | String | yes | product status. enums: ONLINE /PENDING_LAUNCH /PENDING_APPROVAL/VIOLATION_QC_FAILED / OFFLINE |
| `search_condition_do.msr_eu_id` | Number | no | msr eu id |
| `search_condition_do.leaf_category_id` | Number | no | leaf category id |
| `current_page` | Number | yes | current page No. |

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
| `total_page` | Number | yes | total page count of result |
| `success` | Boolean | yes | Request result: success, failure |
| `page_size` | Number | yes | page size.Be aware that when there are too many SKUs under multiple products in the query results, the list page query may time out. You can guide the merchant to add search criteria or reduce the page_size to solve it. |
| `total_count` | Number | yes | total result count |
| `current_page` | Number | yes | current page No. |
| `product_list` | Object[] | yes | product model list |
| `product_list.product_id` | Number | no | product id |
| `product_list.title` | String | no | product title |
| `product_list.image_urls` | String | no | main image of this product |
| `product_list.created_time` | String | no | created time |
| `product_list.modified_time` | String | no | modified time |
| `product_list.product_max_price` | String | no | max price of this product |
| `product_list.product_min_price` | String | no | min price of this product |
| `product_list.currency_code` | String | no | currency code e.g. USD |
| `product_list.leaf_category_id` | Number | no | leaf category id |
| `product_list.shipping_template` | String | no | shipping strategy |
| `product_list.product_audit_status` | Number | no | audit status 1 for audit passed |
| `product_list.audit_failure_type` | String | no | audit failure reason |
| `product_list.total_stocks` | String | no | total stock |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.products.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051568849' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=6046768601' \\
-d 'channel=AE_GLOBAL' \\
-d 'page_size=20' \\
-d 'search_condition_do=%7B%22update_before%22%3A%222024-12-13+16%3A41%3A00%22%2C%22manufacturer_id%22%3A%22-2%22%2C%22msr_eu_id%22%3A%22-2%22%2C%22leaf_category_id%22%3A%22null%22%2C%22product_id%22%3A%22100012313213%22%2C%22update_after%22%3A%222024-08-13+16%3A41%3A00%22%2C%22product_status%22%3A%22ONLINE%22%2C%22create_before%22%3A%222024-12-13+16%3A41%3A00%22%2C%22create_after%22%3A%222024-02-13+16%3A41%3A00%22%7D' \\
-d 'current_page=1' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.products.list')
request.add_api_param('channel_seller_id', '6046768601')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('page_size', '20')
request.add_api_param('search_condition_do', '{\\"update_before\\":\\"2024-12-13 16:41:00\\",\\"manufacturer_id\\":\\"-2\\",\\"msr_eu_id\\":\\"-2\\",\\"leaf_category_id\\":\\"null\\",\\"product_id\\":\\"100012313213\\",\\"update_after\\":\\"2024-08-13 16:41:00\\",\\"product_status\\":\\"ONLINE\\",\\"create_before\\":\\"2024-12-13 16:41:00\\",\\"create_after\\":\\"2024-02-13 16:41:00\\"}')
request.add_api_param('current_page', '1')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "total_count": "648",
 "total_page": "33",
 "product_list": [
 {
 "created_time": "2023-01-03 20:32:37",
 "product_max_price": "300",
 "product_min_price": "87",
 "image_urls": "http://ae01.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg",
 "title": "test product",
 "currency_code": "USD",
 "product_audit_status": "1",
 "modified_time": "2023-01-03 20:32:37",
 "shipping_template": "777",
 "leaf_category_id": "623",
 "product_id": "100012313213",
 "total_stocks": "30",
 "audit_failure_type": "too expensive"
 }
 ],
 "request_id": "0ba2887315178178017221014",
 "current_page": "3",
 "page_size": "20"
}
```
