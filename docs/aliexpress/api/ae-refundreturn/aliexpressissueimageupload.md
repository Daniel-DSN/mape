# Seller uploads evidence images for the dispute

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Refund&return
- **docId**: 494

## Overview

Seller uploads evidence images for the dispute

- **Last modified**: 2022-03-29 19:40:42
- **Views**: 4030
- **Auth type**: 1
- **Path**: `aliexpress.issue.image.upload`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `buyer_login_id` | String | yes | Buyer's login account |
| `extension` | String | yes | File extension |
| `image_bytes` | byte[] | no | Image content (byte stream) |
| `issue_id` | Number | yes | Dispute ID |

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
| `result_object` | Boolean | no | Returns a success/failure indicator |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.issue.image.upload' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051599015' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'buyer_login_id=tom' \\
-d 'extension=jpg' \\
-F 'image_bytes=@IopSdk.img' \\
-d 'issue_id=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.issue.image.upload')
request.add_api_param('buyer_login_id', 'tom')
request.add_api_param('extension', 'jpg')
request.add_file_param('image_bytes',open('/Users/IopSdk.py').read())
request.add_api_param('issue_id', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result_object": "true",
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `4004` | This dispute cannot be operated, please go to the dispute backend for operation! | This dispute cannot be handled here. Please proceed to the dispute management backend to operate it. |
