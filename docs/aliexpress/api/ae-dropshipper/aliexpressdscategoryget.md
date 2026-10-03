# API for fetch AE Category's ID and Category Name

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1304

## Overview

It is an API for fetch AE Category's ID and Category Name:

- We export level categories

- We support i18n categories names. Supported languages: hi
de
ru
pt
ko
in
en
it
fr
zh
es
iw
ar
vi
th
uk
ja
id
pl
he
nl
tr 

- If you have level 3 category's id or level 4, you can query to parent category info(level 2) from this API


- **Last modified**: 2023-06-19 12:23:38
- **Views**: 16174
- **Auth type**: 0
- **Path**: `aliexpress.ds.category.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `categoryId` | String | no | categoryId |
| `language` | String | no | language:hi de ru pt ko in en it fr zh es iw ar vi th uk ja id pl he nl tr |
| `app_signature` | String | no | signature |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `resp_result` | Object | no | Respond result |
| `resp_result.resp_code` | Number | no | Respond status code |
| `resp_result.resp_msg` | String | no | Description of the respond status code |
| `resp_result.result` | Object | no | Detail of the respond |
| `resp_result.result.categories` | Object[] | no | category |
| `resp_result.result.categories.category_id` | Number | no | Category ID |
| `resp_result.result.categories.category_name` | String | no | Category Name |
| `resp_result.result.categories.parent_category_id` | Number | no | Parent category ID |
| `resp_result.result.total_result_count` | Number | no | Respond result count |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.category.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051578772' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'categoryId=15' \\
-d 'language=en' \\
-d 'app_signature=your+signature' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.category.get')
request.add_api_param('categoryId', '15')
request.add_api_param('language', 'en')
request.add_api_param('app_signature', 'your signature')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "resp_result": {
 "result": {
 "total_result_count": "111",
 "categories": [
 {
 "parent_category_id": "22222",
 "category_name": "dress",
 "category_id": "111111"
 }
 ]
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `UnsupportedParamMapping` | UnsupportedParamMapping | Unsupported parameters, please check the parameters |
