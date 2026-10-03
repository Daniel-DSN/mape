# Overseas Managed Stores - Sellers can independentl

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 6689

## Overview

Overseas Store Hosting - Platform Recommendations 

- **Last modified**: 2026-05-27 15:16:35
- **Views**: 1183
- **Auth type**: 1
- **Path**: `aliexpress.local.service.seller.self.hscode.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |
| `page_num` | Number | no | page number |
| `page_size` | Number | no | page size |
| `language` | String | yes | language |
| `seller_self_hs_code` | String | no | The seller filled in the hsCode. |
| `fuzzy_search_content` | String | no | Fuzzy search content |
| `need_query_tax_rate` | Boolean | yes | need to check the tax rate |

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
| `result.total` | Number | yes | total |
| `result.cur_page` | Number | yes | current page |
| `result.seller_search_tax_rate_value_dtolist` | Object[] | yes | result |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level` | String | yes | {} |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level.tax_rate` | String | yes | tax rate |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level.tax_rate_level` | String | yes | tax rate level |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level.country_code` | String | yes | country code |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level.country_value_id` | String | yes | The valudeId of the country in the category |
| `result.seller_search_tax_rate_value_dtolist.cur_country_tax_rate_level.country_name` | String | yes | country name |
| `result.seller_search_tax_rate_value_dtolist.hs_code` | String | yes | hs code |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist` | String | yes | [] |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist.tax_rate` | String | yes | tax rate |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist.tax_rate_level` | String | yes | tax rate level |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist.country_code` | String | yes | country code |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist.country_value_id` | String | yes | The valudeId of the country in the category |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_level_dolist.country_name` | String | yes | country name |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_type` | String | yes | tax rate type |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_content_dolist` | Object[] | yes | [] |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_content_dolist.tax_title` | String | yes | tax title |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_content_dolist.tax_desc` | String | yes | tax desc |
| `result.seller_search_tax_rate_value_dtolist.tax_rate_content_dolist.tax_digit` | String | yes | 4 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.seller.self.hscode.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051564475' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'channel=AE_GLOBAL' \\
-d 'page_num=1' \\
-d 'page_size=5' \\
-d 'language=en' \\
-d 'seller_self_hs_code=345654' \\
-d 'fuzzy_search_content=shoes' \\
-d 'need_query_tax_rate=true' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.seller.self.hscode.query')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('page_num', '1')
request.add_api_param('page_size', '5')
request.add_api_param('language', 'en')
request.add_api_param('seller_self_hs_code', '345654')
request.add_api_param('fuzzy_search_content', 'shoes')
request.add_api_param('need_query_tax_rate', 'true')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "seller_search_tax_rate_value_dtolist": [
 {
 "cur_country_tax_rate_level": {
 "country_code": "ES",
 "country_value_id": "123",
 "country_name": "西班牙",
 "tax_rate": "12%",
 "tax_rate_level": "standard"
 },
 "tax_rate_type": "1/0",
 "tax_rate_content_dolist": [
 {
 "tax_desc": "text tax desc",
 "tax_title": "test tax title",
 "tax_digit": "tax digit"
 }
 ],
 "hs_code": "test desc",
 "tax_rate_level_dolist": {
 "country_code": "ES",
 "country_value_id": "123",
 "country_name": "西班牙",
 "tax_rate": "12%",
 "tax_rate_level": "standard"
 }
 }
 ],
 "total": "3",
 "cur_page": "12"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
