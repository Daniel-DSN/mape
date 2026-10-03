# Fetch items with feedname in simple model

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1649

## Overview

fetch item id list by feedname

- **Last modified**: 2024-07-18 14:21:30
- **Views**: 8343
- **Auth type**: 1
- **Path**: `aliexpress.ds.feed.itemids.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `page_size` | Number | no | number of each page |
| `category_id` | String | no | first level category id, you can get from category query |
| `feed_name` | String | yes | query api ‘aliexpress.ds.feedname.get’ |
| `search_id` | String | no |  |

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
| `result` | Object | yes | result object |
| `result.products` | Number[] | yes | item id list |
| `result.search_id` | String | no | search id, put it in the next request. Only valid in 1 minutes |
| `result.total` | Number | no | total item id left  |
| `rsp_msg` | String | yes | result msg |
| `rsp_code` | Number | yes | result code |
| `ret` | Boolean | no | true is success, false for fail |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.feed.itemids.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579694' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'page_size=200' \\
-d 'category_id=21' \\
-d 'feed_name=DS+bestseller' \\
-d 'search_id=abc123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.feed.itemids.get')
request.add_api_param('page_size', '200')
request.add_api_param('category_id', '21')
request.add_api_param('feed_name', 'DS bestseller')
request.add_api_param('search_id', 'abc123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "total": "total item id left ",
 "products": [],
 "search_id": "search id"
 },
 "ret": "true",
 "code": "0",
 "rsp_code": "200",
 "rsp_msg": "success",
 "request_id": "0ba2887315178178017221014"
}
```
