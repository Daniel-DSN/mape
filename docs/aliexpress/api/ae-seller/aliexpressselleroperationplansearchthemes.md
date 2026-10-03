# 商机主题列表查询

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7469

## Overview

商机主题列表查询

- **Last modified**: 2026-07-02 09:45:27
- **Views**: 926
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.searchThemes`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `country_code_list` | String[] | no | country code |
| `theme_selling_features_search` | String | no | theme selling features |
| `effective_end_time` | Number | no | END TIME |
| `theme_id` | String | no | theme id |
| `page_size` | Number | no | pagesize |
| `plan_name` | String | no | plan name |
| `language` | String | no | language |
| `effective_start_time` | Number | no | start time |
| `channel_seller_id` | Number | yes | channel seller id |
| `theme_title` | String | no | theme title |
| `plan_id_list` | Number[] | no | plan id |
| `page_index` | Number | no | page no |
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
| `result.page_total` | Number | yes | page total |
| `result.data` | Object[] | yes | data |
| `result.data.reason` | String[] | yes | reason |
| `result.data.plan_type` | Number | yes | plan type |
| `result.data.plan_benefits` | String[] | yes | benefit |
| `result.data.theme_id` | String | yes | theme id |
| `result.data.title` | String | yes | title |
| `result.data.display_features` | String[] | yes | display feature |
| `result.data.image_url_list` | String[] | yes | image |
| `result.data.product_properties_desc` | String | yes | properties |
| `result.data.country_name` | String | yes | country |
| `result.data.id` | Number | yes | id |
| `result.data.hot_sell_score` | Object | yes | hot seller score |
| `result.data.category_id` | Number[] | no | 类目id |
| `result.page_index` | Number | yes | page index |
| `result.success` | Boolean | yes | success |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total count |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.searchThemes' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051591180' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'country_code_list=%5B%22CN%22%5D' \\
-d 'theme_selling_features_search=%E9%98%B2%E6%BB%91' \\
-d 'effective_end_time=1782615836092' \\
-d 'theme_id=1234' \\
-d 'page_size=10' \\
-d 'plan_name=%E8%AE%A1%E5%88%92' \\
-d 'language=en_US' \\
-d 'effective_start_time=1782615836010' \\
-d 'channel_seller_id=2678881002' \\
-d 'theme_title=%E4%B8%BB%E9%A2%98' \\
-d 'plan_id_list=%5B123%5D' \\
-d 'page_index=1' \\
-d 'category_id=132' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.searchThemes')
request.add_api_param('country_code_list', '[\\"CN\\"]')
request.add_api_param('theme_selling_features_search', '\防\滑')
request.add_api_param('effective_end_time', '1782615836092')
request.add_api_param('theme_id', '1234')
request.add_api_param('page_size', '10')
request.add_api_param('plan_name', '\计\划')
request.add_api_param('language', 'en_US')
request.add_api_param('effective_start_time', '1782615836010')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('theme_title', '\主\题')
request.add_api_param('plan_id_list', '[123]')
request.add_api_param('page_index', '1')
request.add_api_param('category_id', '132')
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
 "reason": [
 "预测用户心智强，流量转化率高"
 ],
 "plan_type": "29",
 "hot_sell_score": {},
 "category_id": [
 123,
 12
 ],
 "display_features": [
 "合成革 复古 百搭"
 ],
 "theme_id": "intent_20260514_eu2_27_0#36",
 "country_name": "德国",
 "id": "113608",
 "title": "dailyLi-Ning Yuebai Retro Skate Shoes Synthetic Leather Classic热招中",
 "product_properties_desc": "Toe Shape:Round Toe;Occasion:Daily Commute/Casual Sports;Target Audience:Couples;Outsole Material:EVA/Rubber;Style:Retro;Shaft Height:Low Top;Pattern Elements:Stitched Seam;Upper Material:Synthetic Leather;Closure Type:Lace-Up;Specific Style:Skateboard Shoes",
 "image_url_list": [
 "https://img.alicdn.com/imgextra/i2/92688455/O1CN01S573WO2CKRsunWjWA_!!4611686018427383879-0-item_pic.jpg"
 ],
 "plan_benefits": [
 "专属活动扶持"
 ]
 }
 ],
 "page_total": "10",
 "success": "true",
 "total_count": "5",
 "page_index": "1",
 "page_size": "10"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
