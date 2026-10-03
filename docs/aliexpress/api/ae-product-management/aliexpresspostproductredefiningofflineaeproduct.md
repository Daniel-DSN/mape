# Goods off the shelf interface

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 507

## Overview

Goods off the shelf interface. Need to be off the shelf productId parameter specified by the product, separated by a semicolon between multiple products.

- **Last modified**: 2022-03-30 11:39:43
- **Views**: 4449
- **Auth type**: 1
- **Path**: `aliexpress.postproduct.redefining.offlineaeproduct`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `edit_reason` | String | no | Reason for downgrade, currently only used for product diagnostic optimization |
| `product_ids` | String | no | Need to remove the product id. Multiple product IDs separated by semicolons. |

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
| `result.error_details` | Object[] | no | error_details |
| `result.error_details.error_message` | String | no | error_message |
| `result.error_details.error_code` | String | no | error_code |
| `result.error_details.product_ids` | Number[] | no | none |
| `result.modify_count` | Number | no | The number of products successfully under the shelf. |
| `result.product_id` | Number | no | product id |
| `result.success` | Boolean | no | Interface call results. true / false, respectively, that success and failure. |
| `result.error_code` | Number | no | error_code |
| `result.error_message` | String | no | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.postproduct.redefining.offlineaeproduct' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051549584' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'edit_reason=product_diagnosis' \\
-d 'product_ids=109827%3B109828' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.postproduct.redefining.offlineaeproduct')
request.add_api_param('edit_reason', 'product_diagnosis')
request.add_api_param('product_ids', '109827;109828')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "error_details": [
 {
 "error_message": "Product is in activity, can not operate",
 "product_ids": [],
 "error_code": "0"
 }
 ],
 "modify_count": "4",
 "success": "true或false",
 "product_id": "0",
 "error_code": "16009999"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
