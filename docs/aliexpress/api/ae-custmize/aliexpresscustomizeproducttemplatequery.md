# customize product template query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Custmize
- **docId**: 1766

## Overview

customize product template query

- **Last modified**: 2024-12-25 17:18:48
- **Views**: 1529
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.template.query`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | request |
| `param0.item_id` | Number | yes | item id |
| `param0.locale` | String | yes | language |
| `param0.sku_id` | Number | yes | sku id |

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
| `result` | Object | yes | result |
| `result.data` | Object | yes | data |
| `result.data.customize_template` | Object | yes | customize template |
| `result.data.customize_template.pic_width` | Number | yes | pic_width |
| `result.data.customize_template.item_id` | Number | yes | item_id |
| `result.data.customize_template.pic_url` | String | yes | pic_url |
| `result.data.customize_template.pic_height` | Number | yes | pic_height |
| `result.data.customize_template.customize_template_items` | Object[] | yes | template list |
| `result.data.customize_template.customize_template_items.limit_rect_f` | Object | yes | limitRectF |
| `result.data.customize_template.customize_template_items.limit_rect_f.container_height` | Number | yes | container_height |
| `result.data.customize_template.customize_template_items.limit_rect_f.top` | Number | yes | top |
| `result.data.customize_template.customize_template_items.limit_rect_f.left` | Number | yes | left |
| `result.data.customize_template.customize_template_items.limit_rect_f.width` | Number | yes | width |
| `result.data.customize_template.customize_template_items.limit_rect_f.container_width` | Number | yes | container_width |
| `result.data.customize_template.customize_template_items.limit_rect_f.height` | Number | yes | height |
| `result.data.customize_template.customize_template_items.max_size` | Number | yes | max_size |
| `result.data.customize_template.customize_template_items.title` | String | yes | title |
| `result.data.customize_template.customize_template_items.type` | String | yes | type |
| `result.data.customize_template.customize_template_items.order` | Number | yes | order |
| `result.data.customize_template.customize_template_id` | String | yes | customize_template_id |
| `result.data.customize_template.sku_id` | Number | yes | sku_id |
| `result.success` | Boolean | yes | success |
| `result.error_code` | String | yes | error_code |
| `result.error_msg` | String | yes | error_msg |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.customize.product.template.query?timestamp=1791051576859&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&param0=%7B%22item_id%22%3A%22123%22%2C%22sku_id%22%3A%22123%22%2C%22locale%22%3A%22en_US%22%7D'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.template.query','GET')
request.add_api_param('param0', '{\\"item_id\\":\\"123\\",\\"sku_id\\":\\"123\\",\\"locale\\":\\"en_US\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_msg": "null",
 "data": {
 "customize_template": {
 "customize_template_items": [
 {
 "limit_rect_f": {
 "container_height": "600",
 "top": "186",
 "left": "165",
 "width": "185",
 "container_width": "600",
 "height": "185"
 },
 "title": "image 1",
 "type": "image",
 "max_size": "3072",
 "order": "1"
 }
 ],
 "pic_height": "600",
 "item_id": "1005007132916397",
 "customize_template_id": "1234",
 "sku_id": "123",
 "pic_url": "https://xxx.jpeg",
 "pic_width": "600"
 }
 },
 "success": "true",
 "error_code": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
