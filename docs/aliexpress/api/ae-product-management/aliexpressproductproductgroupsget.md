# Get the current member's product grouping

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 586

## Overview

Get the current member's product grouping

- **Last modified**: 2022-04-01 18:03:53
- **Views**: 3011
- **Auth type**: 1
- **Path**: `aliexpress.product.productgroups.get`
- **Method**: `GET/POST`

## Request parameters

_(none)_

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
| `result.target_list` | Object[] | no | Product Group Information |
| `result.target_list.child_group_list` | Object[] | no | subgroup list |
| `result.target_list.child_group_list.group_name` | String | no | subgroup name |
| `result.target_list.child_group_list.group_id` | Number | no | product subgroup id |
| `result.target_list.group_name` | String | no | group name |
| `result.target_list.group_id` | Number | no | group id |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.productgroups.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547817' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.productgroups.get')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "target_list": [
 {
 "group_name": "test112fasdfds",
 "group_id": "262007001",
 "child_group_list": [
 {
 "group_name": "test112fasdfds",
 "group_id": "262007001"
 }
 ]
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
