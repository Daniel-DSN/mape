# ae dropshiper image search v2

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1748

## Overview

ae dropshiper image search v2

- **Last modified**: 2024-12-04 19:26:33
- **Views**: 6802
- **Auth type**: 1
- **Path**: `aliexpress.ds.image.searchV2`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | no | param0 |
| `param0.search_type` | String | no | image search type(same/similar) |
| `param0.image_base64` | String | no | image encoded using base64 |
| `param0.currency` | String | no | currency |
| `param0.lang` | String | no | language |
| `param0.sort_type` | String | no | sort type(price/orders) |
| `param0.sort_order` | String | no | sort order(asc/desc) |
| `param0.ship_to` | String | no | ship to country |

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
| `result` | Object | yes | result |
| `result.messages` | String | yes | message |
| `result.empty` | Boolean | yes | empty |
| `result.ret` | Boolean | yes | ret |
| `result.code` | String | yes | code |
| `result.data` | Object[] | yes | data |
| `result.data.product_main_image_url` | String | yes | product_main_image_url |
| `result.data.target_original_price_currency` | String | yes | target_original_price_currency |
| `result.data.evaluate_rate` | String | yes | evaluate_rate |
| `result.data.target_original_price` | String | yes | target_original_price |
| `result.data.shop_id` | Number | yes | shop_id |
| `result.data.second_level_category_title` | String | yes | second_level_category_title |
| `result.data.ship_from` | String | no | US |
| `result.data.similarity_score` | String | no | similarity score |
| `result.data.first_level_category_id` | String | yes | first_level_category_id |
| `result.data.product_id` | String | yes | product_id |
| `result.data.target_sale_price_currency` | String | yes | target_sale_price_currency |
| `result.data.discount` | String | yes | discount |
| `result.data.second_level_category_id` | String | yes | second_level_category_id |
| `result.data.latest_volume` | String | yes | latest_volume |
| `result.data.product_title` | String | yes | product_title |
| `result.data.product_detail_url` | String | yes | product_detail_url |
| `result.data.first_level_category_title` | String | yes | first_level_category_title |
| `result.data.target_sale_price` | String | yes | target_sale_price |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.image.searchV2' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051577362' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22sort_type%22%3A%22price%22%2C%22image_base64%22%3A%22imageBase64%22%2C%22currency%22%3A%22USD%22%2C%22lang%22%3A%22en%22%2C%22search_type%22%3A%22same%22%2C%22sort_order%22%3A%22asc%22%2C%22ship_to%22%3A%22US%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.image.searchV2')
request.add_api_param('param0', '{\\"sort_type\\":\\"price\\",\\"image_base64\\":\\"imageBase64\\",\\"currency\\":\\"USD\\",\\"lang\\":\\"en\\",\\"search_type\\":\\"same\\",\\"sort_order\\":\\"asc\\",\\"ship_to\\":\\"US\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "code": "null",
 "data": [
 {
 "latest_volume": "25",
 "ship_from": "US",
 "product_detail_url": "https://www.aliexpress.com/item/1005006918079912.html?skuId\=12000038722872673\&pdp_ext_f\=%7B%22sku_id%22%3A%2212000038722872673%22%7D",
 "target_sale_price": "2532",
 "second_level_category_id": "1417",
 "discount": "65",
 "product_main_image_url": "//ae-pic-a1.aliexpress-media.com/kf/S4ecd9088593344a1b794f748c06dc3b0R/12-16-8-21V-Cordless-Drill-Rechargeable-Electric-Screwdriver-Lithium-Battery-Household-Multi-function-2-Speed.jpg_350x350xz.jpg",
 "evaluate_rate": "4.4",
 "first_level_category_id": "1420",
 "target_sale_price_currency": "USD",
 "product_title": "12/16.8/21V Cordless Drill Rechargeable Electric Screwdriver Lithium Battery Household Multi-function 2 Speed Power Tools",
 "shop_id": "1103438687",
 "second_level_category_title": "Power Tools",
 "target_original_price_currency": "USD",
 "product_id": "1005006918079912",
 "first_level_category_title": "Tools",
 "similarity_score": "0.967",
 "target_original_price": "7353"
 }
 ],
 "messages": "null",
 "empty": "false"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
