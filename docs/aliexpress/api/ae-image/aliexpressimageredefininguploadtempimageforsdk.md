# Upload images and PDF files

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Image
- **docId**: 668

## Overview

An API for uploading images, which can be used to upload images and PDF files.

- **Last modified**: 2022-04-07 16:12:34
- **Views**: 4667
- **Auth type**: 1
- **Path**: `aliexpress.image.redefining.uploadtempimageforsdk`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file_data` | byte[] | no | 字符串形式的图片文件二进制数据流 |
| `src_file_name` | String | no | 图片原名。支持的图片格式：jpg, jpeg, gif |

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
| `result.height` | Number | no | 12345 |
| `result.src_file_name` | String | no | filename |
| `result.is_success` | Boolean | no | isSuccess |
| `result.url` | String | no | url |
| `result.width` | Number | no | width |
| `result.error_code` | Number | no | errorCode |
| `result.error_message` | String | no | errorMessage |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.image.redefining.uploadtempimageforsdk' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051583412' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-F 'file_data=@IopSdk.img' \\
-d 'src_file_name=1.jpg' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.image.redefining.uploadtempimageforsdk')
request.add_file_param('file_data',open('/Users/IopSdk.py').read())
request.add_api_param('src_file_name', '1.jpg')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "src_file_name": "1.jpg",
 "width": "800",
 "error_code": "16009999",
 "is_success": "true",
 "url": "http://g02.a.alicdn.com/kf/HTB1U07VIVXXXXaiaXXXq6xXFXXXu.jpg",
 "height": "800"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `110002` | SIZE TOO LARGE | testdsc |
