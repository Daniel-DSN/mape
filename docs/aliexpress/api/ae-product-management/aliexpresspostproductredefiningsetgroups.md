# Set product group

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 689

## Overview

Set group for the product. A product can belong to at most 3 groups


- **Last modified**: 2022-04-07 16:13:12
- **Views**: 3131
- **Auth type**: 1
- **Path**: `aliexpress.postproduct.redefining.setgroups`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | no | product ID |
| `group_ids` | String | no | Group IDs, separated by , |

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
| `result.error_code` | Number | no | error_code |
| `result.error_message` | String | no | error_message |
| `result.success` | Boolean | no | calling API result.true or false |
| `result.target_list` | Number[] | no | A list of product groupings that have been successfully bound. |
| `result.time_stamp` | String | no | Time of this operation |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.postproduct.redefining.setgroups' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051548188' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_id=1005005270241178' \\
-d 'group_ids=254562048' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.postproduct.redefining.setgroups')
request.add_api_param('product_id', '1005005270241178')
request.add_api_param('group_ids', '254562048')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "You must select a sub-group",
 "target_list": [
 1001,
 2002
 ],
 "time_stamp": "本次操作的时间",
 "success": "true",
 "error_code": "30250021"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `30250021` | You must select a sub-group | You must select a sub-group |
| `CHK_SKU_LOGISTIC_ATTR_EMPTY` | SKU logistics attributes updated. Please refresh and fill in again. | Please fill in the logistics attribute fields correctly. |
| `-99999` | 商品正在平台审核流程中（PRODUCT_IN_AUDIT_PENDING），审核期间禁止编辑操作（包括设置分组），错误码-99999为非数字错误码的兜底值 | 1. The product is currently under platform review and cannot be modified (including group assignment) until the review is completed. Please wait for the review to finish and retry. 2. Before calling this API, check the product status via the product query API and skip products that are still pending review to avoid batch failures. |
