# Overseas Store Hosting - Platform Recommendations

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 6682

## Overview

Overseas Store Hosting - Platform Recommendations 

- **Last modified**: 2026-05-27 00:38:33
- **Views**: 1088
- **Auth type**: 1
- **Path**: `aliexpress.local.service.plat.hscode.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `pic_main_url` | String | yes | main picture |
| `item_title` | String | yes | title of en |
| `leaf_category_id` | String | yes | category id |
| `item_property_list` | Object[] | yes | category property list |
| `item_property_list.property_name` | String | yes | property name |
| `item_property_list.value_name` | String | yes | value_name |
| `channel_seller_id` | String | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |
| `channel` | String | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |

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
| `tax_rate_value_dto` | Object | no | Platform recommendations for hsCode and tax rates |
| `tax_rate_value_dto.tax_rate_type` | String | no | tax type |
| `tax_rate_value_dto.hs_code` | String | no | hsCode |
| `tax_rate_value_dto.tax_rate_content_list` | Object[] | no | Tax code level list (2-digit/4-digit/6-digit tax codes and descriptions) |
| `tax_rate_value_dto.tax_rate_content_list.tax_title` | String | no | Tax code title/name |
| `tax_rate_value_dto.tax_rate_content_list.tax_desc` | String | no | Tax code description/encoded value |
| `tax_rate_value_dto.tax_rate_content_list.tax_digit` | String | no | Number of digits (2/4/6) |
| `tax_rate_value_dto.cur_country_tax` | Object | no | Domestic tax rate levels |
| `tax_rate_value_dto.cur_country_tax.tax_rate_level` | String | no | Tax rate class description |
| `tax_rate_value_dto.cur_country_tax.tax_rate` | String | no | tax |
| `tax_rate_value_dto.cur_country_tax.country_code` | String | no | country code |
| `tax_rate_value_dto.cur_country_tax.country_name` | String | no | country name |
| `tax_rate_value_dto.cur_country_tax.country_value_id` | String | no | The corresponding national category valudeId |
| `tax_rate_value_dto.tax_rate_level_list` | Object[] | no | Tax Rate Bracket List |
| `tax_rate_value_dto.tax_rate_level_list.tax_rate_level` | String | no | Tax rate class description |
| `tax_rate_value_dto.tax_rate_level_list.tax_rate` | String | no | tax |
| `tax_rate_value_dto.tax_rate_level_list.country_code` | String | no | country code |
| `tax_rate_value_dto.tax_rate_level_list.country_name` | String | no | country name |
| `tax_rate_value_dto.tax_rate_level_list.country_value_id` | String | no | The corresponding national category valudeId |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.plat.hscode.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051566212' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'pic_main_url=https%3A%2F%2Fae-pic-a1.aliexpress-media.com%2Fkf%2FS2fc90b448f5e4817bde7b872484c88c6T.jpg' \\
-d 'item_title=title+for+test' \\
-d 'leaf_category_id=123432' \\
-d 'item_property_list=%5B%7B%22value_name%22%3A%222%22%2C%22property_name%22%3A%22None%22%7D%5D' \\
-d 'channel_seller_id=2678881002' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.plat.hscode.query')
request.add_api_param('pic_main_url', 'https://ae-pic-a1.aliexpress-media.com/kf/S2fc90b448f5e4817bde7b872484c88c6T.jpg')
request.add_api_param('item_title', 'title for test')
request.add_api_param('leaf_category_id', '123432')
request.add_api_param('item_property_list', '[{\\"value_name\\":\\"2\\",\\"property_name\\":\\"None\\"}]')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('channel', 'AE_GLOBAL')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "request_id": "0ba2887315178178017221014",
 "tax_rate_value_dto": {
 "tax_rate_content_list": [
 {
 "tax_desc": "test desc",
 "tax_title": "test title",
 "tax_digit": "2"
 }
 ],
 "tax_rate_level_list": [
 {
 "country_code": "ES",
 "country_name": "西班牙",
 "country_value_id": "123",
 "tax_rate": "12%",
 "tax_rate_level": "标准"
 }
 ],
 "tax_rate_type": "1",
 "cur_country_tax": {
 "country_code": "ES",
 "country_name": "西班牙",
 "country_value_id": "123",
 "tax_rate": "12%",
 "tax_rate_level": "标准"
 },
 "hs_code": "123321"
 }
}
```
