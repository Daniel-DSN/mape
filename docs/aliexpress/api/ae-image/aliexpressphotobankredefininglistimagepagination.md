# Paged query images in photobank

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Image
- **docId**: 671

## Overview

Query information of images in photobank by page.


- **Last modified**: 2022-04-07 16:12:38
- **Views**: 12495
- **Auth type**: 1
- **Path**: `aliexpress.photobank.redefining.listimagepagination`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `aeop_image_pagination_request` | Object | no | request |
| `aeop_image_pagination_request.current_page` | Number | no | current page |
| `aeop_image_pagination_request.group_id` | String | no | group id |
| `aeop_image_pagination_request.location_type` | String | no | location of the group: allGroup, temp, subGroup, unGroup. When location_type is indicated as allGroup,temp,unGroup, group_id will be ignored. When location_type is indicated as subGroup, group_id needs to be passed. |
| `aeop_image_pagination_request.page_size` | Number | no | page size |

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
| `result.images` | Object[] | no | image query results |
| `result.images.display_name` | String | no | displayed name of the image in photobank |
| `result.images.file_size` | Number | no | image size |
| `result.images.gmt_create` | String | no | create time |
| `result.images.gmt_modified` | String | no | modified time |
| `result.images.group_id` | String | no | group id in photobank of the image |
| `result.images.height` | Number | no | height |
| `result.images.iid` | Number | no | the identifier of this image in photobank, usually used for deleting the image and free the space of photobank for seller |
| `result.images.reference_count` | Number | no | the reference count of the image, deprecated. |
| `result.images.status` | String | no | status |
| `result.images.url` | String | no | image url stored in Aliexpress |
| `result.images.width` | Number | no | width |
| `result.query` | Object | no | query request |
| `result.query.current_page` | Number | no | current page |
| `result.query.group_id` | String | no | group id in photobank of the image |
| `result.query.location_type` | String | no | location type |
| `result.query.page_size` | Number | no | page size |
| `result.success` | Boolean | no | success or not |
| `result.total` | Number | no | total number of images based on this query |
| `result.total_page` | Number | no | total page of images based on this query |
| `result.error_code` | Number | no | error code |
| `result.error_message` | String | no | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.photobank.redefining.listimagepagination' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051581747' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'aeop_image_pagination_request=%7B%22group_id%22%3A%220%22%2C%22current_page%22%3A%220%22%2C%22location_type%22%3A%220%22%2C%22page_size%22%3A%220%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.photobank.redefining.listimagepagination')
request.add_api_param('aeop_image_pagination_request', '{\\"group_id\\":\\"0\\",\\"current_page\\":\\"0\\",\\"location_type\\":\\"0\\",\\"page_size\\":\\"0\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "images": [
 {
 "gmt_create": "0",
 "group_id": "1",
 "iid": "3207108922",
 "width": "588",
 "display_name": "10 E14 6W Warm White 30 SMD LED Spotlight Light Lamp Bulb",
 "gmt_modified": "0",
 "reference_count": "0",
 "file_size": "35151",
 "url": "http://g03.a.alicdn.com/kf/HTB1PP5AGVXXXXaIXXXXq6xXFXXXN/200042360/HTB1PP5AGVXXXXaIXXXXq6xXFXXXN.jpg",
 "height": "421",
 "status": "0"
 }
 ],
 "total": "1468",
 "success": "true",
 "query": {
 "group_id": "1",
 "current_page": "1",
 "location_type": "0",
 "page_size": "19"
 },
 "total_page": "23",
 "error_code": "16009999"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
