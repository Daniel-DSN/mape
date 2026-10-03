# Query the sku attribute information belonged to a specific category

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 796

## Overview

Query the sku attribute information belonged to a specific category, customized for oversea merchants.

- **Last modified**: 2022-04-14 11:59:03
- **Views**: 4753
- **Auth type**: 1
- **Path**: `aliexpress.solution.sku.attribute.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query_sku_attribute_info_request` | Object | no | input parameters |
| `query_sku_attribute_info_request.aliexpress_category_id` | Number | no | aliexpress category ID. aliexpress_category_id and category_id could not be both empty. |
| `query_sku_attribute_info_request.category_id` | String | no | merchant's category ID |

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
| `result` | Object | no | result |
| `result.supporting_sku_attribute_list` | Object[] | no | supported sku attribute lis |
| `result.supporting_sku_attribute_list.aliexpress_sku_name` | String | no | aliexpress sku name, the same field when indicating the sku_name for posting product |
| `result.supporting_sku_attribute_list.required` | Boolean | no | Indicates whether this sku attribute is mandatory under this category |
| `result.supporting_sku_attribute_list.aliexpress_sku_value_list` | Object[] | no | aliexpress sku value list |
| `result.supporting_sku_attribute_list.aliexpress_sku_value_list.aliexpress_sku_valueId` | Number | no | aliexpressSkuValueId |
| `result.supporting_sku_attribute_list.aliexpress_sku_value_list.aliexpress_sku_value_name` | String | no | aliexpress sku value name |
| `result.supporting_sku_attribute_list.support_customized_name` | Boolean | no | whether the corresponding aliexpress_sku_name support customized name by merchants |
| `result.supporting_sku_attribute_list.support_customized_picture` | Boolean | no | whether the corresponding aliexpress_sku_name support customized picture |
| `result.supporting_common_attribute_list` | Object[] | no | common attributes under a specific category |
| `result.supporting_common_attribute_list.aliexpress_common_attribute_name_id` | Number | no | aliexpress common attribute name id |
| `result.supporting_common_attribute_list.aliexpress_common_attribute_name` | String | no | aliexpress common attribute name |
| `result.supporting_common_attribute_list.required` | Boolean | no | whether the common attribute is required under this category |
| `result.supporting_common_attribute_list.aliexpress_common_attribute_value_list` | Object[] | no | aliexpress common attribute value list |
| `result.supporting_common_attribute_list.aliexpress_common_attribute_value_list.aliexpress_common_attribute_value_id` | Number | no | aliexpress common attribute value id |
| `result.supporting_common_attribute_list.aliexpress_common_attribute_value_list.aliexpress_common_attribute_value` | String | no | aliexpress common attribute value |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.sku.attribute.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051598305' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'query_sku_attribute_info_request=%7B%22category_id%22%3A%2211112222%22%2C%22aliexpress_category_id%22%3A%22200000801%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.sku.attribute.query')
request.add_api_param('query_sku_attribute_info_request', '{\\"category_id\\":\\"11112222\\",\\"aliexpress_category_id\\":\\"200000801\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "supporting_common_attribute_list": [
 {
 "aliexpress_common_attribute_value_list": [
 {
 "aliexpress_common_attribute_value_id": "47",
 "aliexpress_common_attribute_value": "Cotton"
 }
 ],
 "aliexpress_common_attribute_name_id": "10",
 "aliexpress_common_attribute_name": "Material",
 "required": "true"
 }
 ],
 "supporting_sku_attribute_list": [
 {
 "aliexpress_sku_name": "Color",
 "aliexpress_sku_value_list": [
 {
 "aliexpress_sku_value_name": "Blue",
 "aliexpress_sku_valueId": "12345"
 }
 ],
 "support_customized_picture": "true",
 "support_customized_name": "true",
 "required": "false"
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `:42001` | Category not found, please input valid category id | Category not found, please input valid category id |
