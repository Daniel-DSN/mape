# aliexpress.solution.hscode.query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 764

## Overview

API for Logistics ISVs to obtain the hscode based on the category of the product.

- **Last modified**: 2022-04-12 10:40:10
- **Views**: 1891
- **Auth type**: 0
- **Path**: `aliexpress.solution.hscode.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `country_code` | String | no | country code |
| `category_id` | Number | no | Leaf category ID in Aliexpress |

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
| `hs_code` | String | no | hs code of specific category |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.hscode.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051550302' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'country_code=TR' \\
-d 'category_id=5090301' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.hscode.query')
request.add_api_param('country_code', 'TR')
request.add_api_param('category_id', '5090301')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "request_id": "0ba2887315178178017221014",
 "hs_code": "851712000011"
}
```
