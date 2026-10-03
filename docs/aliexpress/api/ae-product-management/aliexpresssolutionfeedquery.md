# aliexpress.solution.feed.query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 766

## Overview

API for query the execution result of feed.

- **Last modified**: 2022-04-12 10:40:12
- **Views**: 2066
- **Auth type**: 1
- **Path**: `aliexpress.solution.feed.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `job_id` | Number | no | job id |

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
| `job_id` | Number | no | job id |
| `success_item_count` | Number | no | Count of successful items after executed under this job |
| `result_list` | Object[] | no | Result list after all the item_content,which were previously submitted through API:aliexpress.solution.feed.submit, have been executed , including both successful and unsuccessful items. |
| `result_list.item_execution_result` | String | no | Execution result of each item |
| `result_list.item_content_id` | String | no | Corresponding to the item_content_id defined by the seller when invoking the API: aliexpress.solution.feed.submit |
| `total_item_count` | Number | no | Count of total items under this job |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.feed.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051550308' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'job_id=200000000060054475' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.feed.query')
request.add_api_param('job_id', '200000000060054475')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "job_id": "200000000060054475",
 "success_item_count": "1",
 "result_list": [
 {
 "item_content_id": "A00000000Y1",
 "item_execution_result": "{\\"productId\\":33030372006,\\"success\\":true}"
 }
 ],
 "total_item_count": "1",
 "request_id": "0ba2887315178178017221014"
}
```
