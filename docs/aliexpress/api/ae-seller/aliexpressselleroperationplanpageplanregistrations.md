# pagePlanRegistrations

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7445

## Overview

pagePlanRegistrations

- **Last modified**: 2026-07-01 15:51:42
- **Views**: 859
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.pagePlanRegistrations`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `page_size` | Number | no | page size |
| `plan_name` | String | no | plan name |
| `language` | String | no | language |
| `channel_seller_id` | Number | yes | channelSellerId |
| `plan_id_list` | Number[] | no | plan id |
| `page_index` | Number | no | page index |
| `plan_type_list` | Number[] | yes | plan type |
| `plan_match_status` | String | no | match status |
| `registration_source` | Number | no | registrationSource |
| `category_id` | Number | no | category id |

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
| `result.page_total` | Number | yes | total |
| `result.data` | Object[] | yes | data |
| `result.data.benefits` | String[] | yes | benefits |
| `result.data.reject_reason` | String | yes | reason |
| `result.data.category_path` | String | yes | category |
| `result.data.plan_match_status` | Number | yes | matchStatus |
| `result.data.registration_source_desc` | String | yes | registration_source_desc |
| `result.data.plan_id` | Number | yes | planId |
| `result.data.item_info` | Object | yes | item info |
| `result.data.item_info.item_id` | Number | yes | item id |
| `result.data.item_info.image_url` | String | yes | image |
| `result.data.item_info.rectify_image_url` | String | yes | rectify_image_url |
| `result.data.item_info.title` | String | yes | title |
| `result.data.id` | String | yes | id |
| `result.data.plan_info` | Object | yes | plan info |
| `result.data.plan_info.plan_type` | Number | yes | plan type |
| `result.data.plan_info.image_url` | String | yes | image |
| `result.data.plan_info.plan_id` | Number | yes | plan id |
| `result.data.plan_info.title` | String | yes | title |
| `result.data.is_choice_item` | Boolean | yes | is choice |
| `result.data.status` | Number | yes | status |
| `result.page_index` | Number | yes | page index |
| `result.err_code` | String | yes | err code |
| `result.success` | Boolean | yes | success |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total count |
| `result.err_message` | String | yes | err message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.pagePlanRegistrations' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051589063' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'page_size=10' \\
-d 'plan_name=%E5%95%86%E6%9C%BA%E5%90%8D%E7%A7%B0' \\
-d 'language=en_US' \\
-d 'channel_seller_id=2671514005' \\
-d 'plan_id_list=%5B123%5D' \\
-d 'page_index=1' \\
-d 'plan_type_list=%5B28%5D' \\
-d 'plan_match_status=AUDITING' \\
-d 'registration_source=0' \\
-d 'category_id=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.pagePlanRegistrations')
request.add_api_param('page_size', '10')
request.add_api_param('plan_name', '\商\机\名\称')
request.add_api_param('language', 'en_US')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('plan_id_list', '[123]')
request.add_api_param('page_index', '1')
request.add_api_param('plan_type_list', '[28]')
request.add_api_param('plan_match_status', 'AUDITING')
request.add_api_param('registration_source', '0')
request.add_api_param('category_id', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": [
 {
 "benefits": [],
 "item_info": {
 "rectify_image_url": "https://img.alicdn.com/imgextra/i1/O1CN01wt4c601iKVB7AvazX_!!6000000004394-2-tps-112-36.png",
 "item_id": "1005011523664022",
 "image_url": "https://ae-pic-a1.aliexpress-media.com/kf/S6b5e7e70c3e149118904ab71da04fbfd3.png",
 "title": "qiongcang 1212"
 },
 "is_choice_item": "true",
 "category_path": "家居用品\>节庆派对用品\>仿真装饰\>仿真花",
 "plan_match_status": "1",
 "plan_info": {
 "plan_type": "28",
 "image_url": "https://ae-pic-a1.aliexpress-media.com/kf/S1ae65b30b25e4e5793a6b33aeb6d33f1O.jpg",
 "title": "EasterLED灯效复活节藤条花串热招中",
 "plan_id": "17639718"
 },
 "reject_reason": "null",
 "id": "2992",
 "registration_source_desc": "通过商机发品",
 "plan_id": "17639718",
 "status": "1"
 }
 ],
 "page_total": "2",
 "success": "true",
 "total_count": "17",
 "page_index": "1",
 "err_code": "null",
 "page_size": "10",
 "err_message": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
