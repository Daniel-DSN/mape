# Create product group

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 509

## Overview

Create a new product group


- **Last modified**: 2022-03-30 11:39:46
- **Views**: 4537
- **Auth type**: 1
- **Path**: `aliexpress.postproduct.redefining.createproductgroup`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | String | no | Name of the group |
| `parent_id` | Number | no | Parent group ID, 0 means the created group will be on the root level. |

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
| `result.error_message` | String | no | error_message |
| `result.time_stamp` | String | no | time of creating group |
| `result.target` | String | no | new creating group id |
| `result.error_code` | Number | no | error_code |
| `result.success` | Boolean | no | result of calling interface |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.postproduct.redefining.createproductgroup' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547817' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'name=foo' \\
-d 'parent_id=100' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.postproduct.redefining.createproductgroup')
request.add_api_param('name', 'foo')
request.add_api_param('parent_id', '100')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "error",
 "time_stamp": "2018-12-21 15:46:30",
 "success": "true",
 "error_code": "16009999",
 "target": "124"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
