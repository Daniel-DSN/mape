# query customization data in orders

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1786

## Overview

query customization data in orders

- **Last modified**: 2025-02-13 21:15:26
- **Views**: 1437
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.data.query`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `customize_info_id` | Number | yes | customize info id |
| `locale` | String | yes | locale |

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
| `fail` | Boolean | yes | fail |
| `data` | Object | yes | data |
| `data.pic_width` | Number | yes | pic width |
| `data.pic_height` | Number | yes | pic height |
| `data.customize_items` | Object[] | yes | customize item |
| `data.customize_items.limit_rect_f` | Object | yes | limit customize area |
| `data.customize_items.limit_rect_f.top` | Number | yes | top |
| `data.customize_items.limit_rect_f.left` | Number | yes | left |
| `data.customize_items.limit_rect_f.width` | Number | yes | width |
| `data.customize_items.limit_rect_f.height` | Number | yes | height |
| `data.customize_items.attributes` | Object | yes | features |
| `data.customize_items.title` | String | yes | customize text |
| `data.customize_items.type` | String | yes | type |
| `data.customize_items.content_sniping_url` | String | yes | content sniping url |
| `data.customize_items.content` | Object | yes | content |
| `data.customize_items.content_rect_f` | Object | yes | customize area  |
| `data.customize_items.content_rect_f.top` | Number | yes | top |
| `data.customize_items.content_rect_f.left` | Number | yes | left |
| `data.customize_items.content_rect_f.width` | Number | yes | width |
| `data.customize_items.content_rect_f.height` | Number | yes | height |
| `data.mask_pic_height` | Number | yes | mask pic height |
| `data.customize_info_id` | Number | yes | info id |
| `data.pic_url` | String | yes | pic url |
| `data.item_id` | Number | yes | product id |
| `data.mask_pic_width` | Number | yes | mask pic width |
| `data.customize_pic_url` | String | yes | customize pic url |
| `data.sku_id` | Number | yes | sku id |
| `data.mask_pic_url` | String | yes | mask pic url |
| `data.customize_items_json` | String | no | 新版定制数据 |
| `data.components` | String | no | 定制模板快照，参考查询定制模板接口的响应 |
| `data.design_templates` | String | no | 设计模板快照，参考查询定制模板接口的响应 |
| `data.customize_font_list` | String | no | 定制字体列表 |
| `data.customize_template_tag` | String | no | 模板类型 |
| `success` | Boolean | yes | success |
| `error_code` | String | yes | error code |
| `error_msg` | String | yes | error message |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.product.customize.data.query?timestamp=1791051556222&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&customize_info_id=1234&locale=en_US'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.data.query','GET')
request.add_api_param('customize_info_id', '1234')
request.add_api_param('locale', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "fail": "false",
 "error_msg": "xxx",
 "code": "0",
 "data": {
 "components": "[]",
 "item_id": "12345",
 "customize_template_tag": "TEMPLATE",
 "sku_id": "12345",
 "customize_items_json": "{}",
 "customize_font_list": "[]",
 "mask_pic_height": "1000",
 "design_templates": "[]",
 "pic_height": "600",
 "customize_items": [
 {
 "content_sniping_url": "https://ae01.alicdn.com/kf/xxx.jpg",
 "attributes": {},
 "limit_rect_f": {
 "top": "405",
 "left": "0",
 "width": "162",
 "height": "162"
 },
 "content_rect_f": {
 "top": "0",
 "left": "40",
 "width": "80",
 "height": "161"
 },
 "title": "title1",
 "type": "image",
 "content": {}
 }
 ],
 "mask_pic_width": "1000",
 "pic_url": "https://ae01.alicdn.com/kf/xxx.jpg",
 "customize_pic_url": "https://ae01.alicdn.com/kf/xxx.jpg",
 "pic_width": "600",
 "mask_pic_url": "https://ae01.alicdn.com/kf/xxx.jpg",
 "customize_info_id": "12345"
 },
 "success": "true",
 "error_code": "xxx",
 "request_id": "0ba2887315178178017221014"
}
```
