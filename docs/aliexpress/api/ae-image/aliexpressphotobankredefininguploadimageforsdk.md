# Upload images to photo bank

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Image
- **docId**: 617

## Overview

Upload images to photo bank. It provides image_bytes parameter for image's binary data, comparing to another API "uploadimage". It's recommended to use this API instead of uploadimage

- **Last modified**: 2022-04-02 13:48:31
- **Views**: 11284
- **Auth type**: 1
- **Path**: `aliexpress.photobank.redefining.uploadimageforsdk`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `group_id` | String | no | The group id in which the image will be put. If empty, the uploaded image will be put into "Other" group. |
| `image_bytes` | byte[] | no | The binary data of the image, limited to 3MB, 5000*5000 |
| `file_name` | String | no | The file name of the uploaded image, limited to 256 characters |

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
| `result.error_message` | String | no | Error information |
| `result.height` | Number | no | Height of the image (in pixels) |
| `result.status` | String | no | The status of the API call |
| `result.photobank_total_size` | String | no | The capacity of the photo bank (MB) |
| `result.width` | Number | no | Width of the image (in pixels) |
| `result.photobank_used_size` | String | no | The occupied size of the photo bank (MB) |
| `result.file_name` | String | no | The name of the image |
| `result.is_success` | Boolean | no | Whether the API call is successful or not |
| `result.photobank_url` | String | no | URL of the image, which should be used when posting product in the future. |
| `result.error_code` | Number | no | Error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.photobank.redefining.uploadimageforsdk' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051581675' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'group_id=0' \\
-F 'image_bytes=@IopSdk.img' \\
-d 'file_name=0' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.photobank.redefining.uploadimageforsdk')
request.add_api_param('group_id', '0')
request.add_file_param('image_bytes',open('/Users/IopSdk.py').read())
request.add_api_param('file_name', '0')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "photobank_used_size": "96.95",
 "file_name": "test2.png",
 "photobank_total_size": "6144.00",
 "width": "858",
 "error_code": "16009999",
 "is_success": "true",
 "photobank_url": "http://g02.a.alicdn.com/kf/HT",
 "height": "1210",
 "status": "SUCCESS"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
