# Query cascade properties under certain category

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 1791

## Overview

query cascade properties under certain category(only work for cn seller)

- **Last modified**: 2025-02-27 13:54:13
- **Views**: 3228
- **Auth type**: 1
- **Path**: `aliexpress.category.redefining.queryCascadeProperties`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `locale` | String | yes | locale for returning value |
| `category_id` | Number | yes | category id |
| `group_id` | Number | no | industry attribute library id |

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
| `result.success` | Boolean | yes | success |
| `result.category_cascade_properties` | Object[] | yes | category cascade property list |
| `result.category_cascade_properties.features` | String | yes | extra feature |
| `result.category_cascade_properties.value_id` | Number | yes | property value id |
| `result.category_cascade_properties.value_name` | String | yes | property value name ( default in en ） |
| `result.category_cascade_properties.level` | Number | yes | property level |
| `result.category_cascade_properties.sub_values` | Object[] | yes | category cascade property list under this property |
| `result.category_cascade_properties.sub_values.features` | String | yes | extra feature |
| `result.category_cascade_properties.sub_values.value_id` | Number | yes | property value id |
| `result.category_cascade_properties.sub_values.value_name` | String | yes | property value name ( default in en ） |
| `result.category_cascade_properties.sub_values.level` | Number | yes | property level |
| `result.category_cascade_properties.sub_values.sub_values` | String | yes | category cascade property list under this property |
| `result.category_cascade_properties.sub_values.prop_id` | Number | yes | property id |
| `result.category_cascade_properties.sub_values.group_id` | String | yes | group id |
| `result.category_cascade_properties.sub_values.parent_value_id` | Number | yes | parent property value id |
| `result.category_cascade_properties.sub_values.label` | String | yes | property label |
| `result.category_cascade_properties.sub_values.prop_name` | String | yes | property name |
| `result.category_cascade_properties.sub_values.parent_prop_id` | Number | yes | parent property id |
| `result.category_cascade_properties.sub_values.required` | String | yes | whether it is required |
| `result.category_cascade_properties.prop_id` | Number | yes | property id |
| `result.category_cascade_properties.group_id` | String | yes | group id |
| `result.category_cascade_properties.parent_value_id` | String | yes | parent property value id |
| `result.category_cascade_properties.label` | String | yes | property label |
| `result.category_cascade_properties.prop_name` | String | yes | property name |
| `result.category_cascade_properties.parent_prop_id` | String | yes | parent property id |
| `result.category_cascade_properties.required` | String | yes | whether it is required |
| `result.error_message` | String | yes | error message |
| `result.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.category.redefining.queryCascadeProperties' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051597870' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'locale=en_US' \\
-d 'category_id=123' \\
-d 'group_id=2' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.category.redefining.queryCascadeProperties')
request.add_api_param('locale', 'en_US')
request.add_api_param('category_id', '123')
request.add_api_param('group_id', '2')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "null",
 "category_cascade_properties": [
 {
 "prop_name": "Mobile Brand",
 "features": "null",
 "parent_value_id": "null",
 "level": "1",
 "prop_id": "263624052",
 "group_id": "null",
 "parent_prop_id": "null",
 "value_id": "34",
 "label": "Palm",
 "sub_values": [
 {
 "prop_name": "Compatibility by Model",
 "features": "null",
 "parent_value_id": "34",
 "level": "2",
 "prop_id": "263619383",
 "group_id": "null",
 "parent_prop_id": "263624052",
 "value_id": "6516198",
 "label": "palm Pre",
 "sub_values": "null",
 "value_name": "null",
 "required": "null"
 }
 ],
 "value_name": "null",
 "required": "null"
 }
 ],
 "success": "true",
 "error_code": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `42001` | Category not found, please input valid category id | Category not found, please input valid category id |
