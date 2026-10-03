# themePlanQuery

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7468

## Overview

themePlanQuery

- **Last modified**: 2026-07-02 09:45:27
- **Views**: 924
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.searchThemePlans`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `country_code_list` | String[] | no | country code |
| `theme_selling_features_search` | String | no | selling feature |
| `effective_end_time` | Number | no | end time |
| `theme_id` | String | yes | theme id |
| `page_size` | Number | no | page size |
| `plan_name` | String | no | plan name |
| `language` | String | no | language |
| `effective_start_time` | Number | no | start time |
| `channel_seller_id` | Number | yes | channelSellerId |
| `theme_title` | String | no | theme title |
| `plan_id_list` | Number[] | no | plan id |
| `page_index` | Number | no | page index |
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
| `result.data` | Object[] | yes | data |
| `result.data.image_url_list` | String[] | yes | image_url_list |
| `result.data.plan_type` | Number | yes | plan_type |
| `result.data.plan_benefits` | String[] | yes | plan_benefits |
| `result.data.category_path` | String | yes | category_path |
| `result.data.status_text` | String | yes | status |
| `result.data.preferred_opportunity` | Number | yes | preferred_opportunity |
| `result.data.plan_id` | Number | yes | plan_id |
| `result.data.country_name` | String | yes | country_name |
| `result.data.title` | String | yes | title |
| `result.data.sim_score` | String | yes | sim_score |
| `result.data.burst_probability` | String | yes | burst_probability |
| `result.data.is_favorite` | Boolean | yes | is favorite |
| `result.page_index` | Number | yes | page index |
| `result.err_code` | String | yes | err code |
| `result.success` | Boolean | yes | success |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total count |
| `result.err_message` | String | yes | err message |
| `result.page_total` | Number | yes | page total |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.searchThemePlans' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051595144' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'country_code_list=%5B%22CN%22%5D' \\
-d 'theme_selling_features_search=%E9%A2%84%E6%B5%8B' \\
-d 'effective_end_time=1782615836092' \\
-d 'theme_id=intent_20260514_' \\
-d 'page_size=10' \\
-d 'plan_name=%E8%AE%A1%E5%88%92' \\
-d 'language=en_US' \\
-d 'effective_start_time=1782615836092' \\
-d 'channel_seller_id=2671514005' \\
-d 'theme_title=%E4%B8%BB%E9%A2%98' \\
-d 'plan_id_list=%5B123%5D' \\
-d 'page_index=1' \\
-d 'category_id=12' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.searchThemePlans')
request.add_api_param('country_code_list', '[\\"CN\\"]')
request.add_api_param('theme_selling_features_search', '\预\测')
request.add_api_param('effective_end_time', '1782615836092')
request.add_api_param('theme_id', 'intent_20260514_')
request.add_api_param('page_size', '10')
request.add_api_param('plan_name', '\计\划')
request.add_api_param('language', 'en_US')
request.add_api_param('effective_start_time', '1782615836092')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('theme_title', '\主\题')
request.add_api_param('plan_id_list', '[123]')
request.add_api_param('page_index', '1')
request.add_api_param('category_id', '12')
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
 "burst_probability": "2",
 "plan_type": "29",
 "is_favorite": "false",
 "category_path": "运动鞋服及包配\>运动鞋\>板鞋,运动鞋服及包配\>运动鞋\>羽毛球鞋",
 "country_name": "德国",
 "sim_score": "1",
 "status_text": "审核中",
 "title": "李宁月白2 | 板鞋男鞋夏季复古百搭黑色休闲鞋情侣白色运动鞋女鞋",
 "image_url_list": [
 "https://img.alicdn.com/imgextra/i2/92688455/O1CN01S573WO2CKRsunWjWA_!!4611686018427383879-0-item_pic.jpg"
 ],
 "plan_id": "26998583",
 "plan_benefits": [
 "发品绿通"
 ],
 "preferred_opportunity": "0"
 }
 ],
 "page_total": "1",
 "success": "true",
 "total_count": "1",
 "page_index": "1",
 "err_code": "error",
 "page_size": "10",
 "err_message": "msg"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
