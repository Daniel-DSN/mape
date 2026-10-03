# Online AE produc

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 506

## Overview

Online products, separated by ; maximum 50 products could be online at a time.


- **Last modified**: 2022-03-30 11:39:38
- **Views**: 5856
- **Auth type**: 1
- **Path**: `aliexpress.postproduct.redefining.onlineaeproduct`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_ids` | String | no | ids of products which need to put on shelves . Multiple product IDs separated by semicolons. |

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
| `result.error_details.product_ids` | Number[] | no | product_ids |
| `result.modify_count` | Number | no | The number of products successfully under the shelf. |
| `result.product_id` | Number | no | productId |
| `result.success` | Boolean | no | Interface call results. true / false, respectively, that success and failure. |
| `result.error_code` | Number | no | error_code |
| `result.error_message` | String | no | error_message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.postproduct.redefining.onlineaeproduct' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051549227' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_ids=109827%3B109828' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.postproduct.redefining.onlineaeproduct')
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
 "error_message": "Product is in activity",
 "product_ids": [
 50001056157,
 50001056153
 ],
 "error_code": "15"
 }
 ],
 "modify_count": "5",
 "success": "true",
 "product_id": "0",
 "error_code": "11015111"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
