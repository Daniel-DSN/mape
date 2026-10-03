# aliexpress.solution.seller.category.tree.query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 760

## Overview

API for seller to query the category tree. Support only displaying the categories which seller have permissions to publish products.

- **Last modified**: 2022-04-12 10:40:04
- **Views**: 5912
- **Auth type**: 1
- **Path**: `aliexpress.solution.seller.category.tree.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `category_id` | Number | yes | parent category ID. To obtain the root categories, setting the category_id = 0 |
| `filter_no_permission` | Boolean | yes | filter the categories which seller does not have permission |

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
| `children_category_list` | Object[] | no | children category list under category_id |
| `children_category_list.children_category_id` | Number | no | category id |
| `children_category_list.is_leaf_category` | Boolean | no | whether the category is leaf or not |
| `children_category_list.level` | Number | no | level of the categories. As for root categories, the level is 1 |
| `children_category_list.multi_language_names` | String | no | multi langauge names of the categories |
| `is_success` | Boolean | no | whether success or not |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.seller.category.tree.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051596976' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'category_id=509' \\
-d 'filter_no_permission=true' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.seller.category.tree.query')
request.add_api_param('category_id', '509')
request.add_api_param('filter_no_permission', 'true')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "children_category_list": [
 {
 "children_category_id": "5090301",
 "level": "2",
 "multi_language_names": "{ \\"de\\": \\"Mobiltelefon\\", \\"ru\\": \\"Мобильные телефоны\\", \\"pt\\": \\"Telefonia\\", \\"in\\": \\"Ponsel\\", \\"en\\": \\"Mobile Phones\\", \\"it\\": \\"Telefoni cellulari\\", \\"fr\\": \\"Smartphones\\", \\"es\\": \\"Smartphones\\", \\"tr\\": \\"Cep Telefonu\\", \\"nl\\": \\"Mobiele telefoons\\" }",
 "is_leaf_category": "true"
 }
 ],
 "code": "0",
 "is_success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
