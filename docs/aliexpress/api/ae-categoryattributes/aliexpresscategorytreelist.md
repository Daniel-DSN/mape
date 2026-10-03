# Obtain sub category info under a specific category

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 990

## Overview

Query sub-level category info, set category_id as 0 to get the list of first-level categories. When only_with_permission = true, only the categories that current seller has permissions will be returned.

- **Last modified**: 2022-07-28 13:54:10
- **Views**: 8833
- **Auth type**: 1
- **Path**: `aliexpress.category.tree.list`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | If not passed, the data of the corresponding AE ordinary account will be queried by default. For the channel seller ID (which can be queried in this API: global.seller.relation.query), please use the channel_seller_id |
| `only_with_permission` | Boolean | no | whether only query categories with permission |
| `channel` | String | no | Channel (can be queried in this API: global.seller.relation.query) |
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
| `aeop_post_category_list` | Object[] | yes | sub category info list |
| `aeop_post_category_list.features` | Object | yes | category feature, which contains extra data of current category |
| `aeop_post_category_list.names` | Object | yes | mulit-language name of current category |
| `aeop_post_category_list.id` | Number | yes | category id |
| `aeop_post_category_list.isleaf` | Boolean | yes | whether is leaf category(you are only allowed to post product under leaf category) |
| `aeop_post_category_list.level` | String | no | category level |
| `success` | String | yes | success |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.category.tree.list?timestamp=1791051596665&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&channel_seller_id=2671514005&only_with_permission=true&channel=AE_GLOBAL&category_id=0'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.category.tree.list','GET')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('only_with_permission', 'true')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('category_id', '0')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "aeop_post_category_list": [
 {
 "features": {
 "AE_FEATURE_UserDefineSalesProperty": "ES",
 "AE_FEATURE_CAR_TYPE": "car"
 },
 "names": {
 "ru": "Оборудование связи",
 "pt": "Equipamentos de comunica??o",
 "in": "Peralatan komunikasi",
 "en": "Communication Equipment",
 "fr": "?quipements de Communication",
 "zh": "通信设备",
 "es": "Equipos de comunicación"
 },
 "level": "2",
 "id": "100001204",
 "isleaf": "false"
 }
 ],
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `42001` | Category not found, please input valid category id | Please complete the corresponding parameter information which mentatined in the error_msg |
| `10005` |  param is null | param is null |
