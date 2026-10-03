# get product schema

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 759

## Overview

provide a new schema way to post product. With a pair of API, one for getting schema, one for posting instance

- **Last modified**: 2022-04-12 10:40:03
- **Views**: 4947
- **Auth type**: 1
- **Path**: `aliexpress.solution.product.schema.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `aliexpress_category_id` | Number | yes | aliexpress category id. You can get it from category API |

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
| `result.success` | Boolean | no | success flag |
| `result.error_code` | String | no | error code |
| `result.error_message` | String | no | error message |
| `result.schema` | String | no | schema |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.product.schema.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051551873' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'aliexpress_category_id=200000346' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.product.schema.get')
request.add_api_param('aliexpress_category_id', '200000346')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "duplicate sku_code, please check your input",
 "schema": "{}",
 "success": "true",
 "error_code": "F00-00-10007-007"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
