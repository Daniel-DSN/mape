# save product customize info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Custmize
- **docId**: 1761

## Overview

save product customize info

- **Last modified**: 2024-12-24 11:18:29
- **Views**: 2593
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.info.create`
- **Method**: `post`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | 入参 |
| `param0.customize_info` | Object | yes | 定制数据主键ID |
| `param0.customize_info.snapshot_customize_template_id` | String | yes | 定制内容使用的模板ID |
| `param0.customize_info.customize_info_items` | Object[] | yes | 多个子定制项内容 |
| `param0.customize_info.customize_info_items.content_value` | String | yes | 定制项* text类型：文字内容 * image类型：公网可访问的url |
| `param0.customize_info.customize_info_items.type` | String | yes | 类型，如text、image |
| `param0.customize_info.customize_info_items.lint_text` | String | yes | 提示语，多语言 |
| `param0.customize_info.customize_info_items.content_sniping_url` | String | yes | 子定制区域效果图url，即contentRectF和limitRectF的交集区域图像 |
| `param0.customize_info.customize_info_items.order` | Number | yes | 序号 |
| `param0.customize_info.customize_info_items.content_rect_f` | Object | yes | 	 图片或文本内容区域信息 |
| `param0.customize_info.customize_info_items.content_rect_f.container_height` | Number | yes | 底图宽高，由开发者前端自定，长宽相等，仅表示示意图区域大小，不是真实图像大小。用于计算底图区域和定制区域的相对位置和大小关系 |
| `param0.customize_info.customize_info_items.content_rect_f.top` | Number | yes | 定制选择区域左上角 |
| `param0.customize_info.customize_info_items.content_rect_f.left` | Number | yes | 定制选择区域左上角 |
| `param0.customize_info.customize_info_items.content_rect_f.width` | Number | yes | 定制选择区域宽高 |
| `param0.customize_info.customize_info_items.content_rect_f.height` | Number | yes | 定制选择区域宽高 |
| `param0.customize_info.customize_info_items.content_rect_f.container_width` | Number | yes | 底图宽高，由开发者前端自定，长宽相等，仅表示示意图区域大小，不是真实图像大小。用于计算底图区域和定制区域的相对位置和大小关系 |
| `param0.customize_info.customize_pic_url` | String | yes | 定制效果图url |
| `param0.customize_info.customize_info_id` | Number | yes | 定制数据主键ID |
| `param0.locale` | String | yes | 语言 |
| `param0.customize_template` | Object | yes | 定制模板 |
| `param0.customize_template.pic_width` | Number | yes | 底图宽高，固定值，用于计算底图和定制图的相对位置和大小 |
| `param0.customize_template.item_id` | Number | yes | 商品ID |
| `param0.customize_template.pic_url` | String | yes | 底图URL |
| `param0.customize_template.pic_height` | Number | yes | 底图宽高，固定值，用于计算底图和定制图的相对位置和大小 |
| `param0.customize_template.customize_template_id` | String | yes | 模板ID |
| `param0.customize_template.customize_template_items` | Object[] | yes | 多个子定制项模板 |
| `param0.customize_template.customize_template_items.limit_rect_f` | Object | yes | 定制区域限制 |
| `param0.customize_template.customize_template_items.limit_rect_f.container_height` | Number | yes | 底图宽高，由开发者前端自定，长宽相等，仅表示示意图区域大小，不是真实图像大小。用于计算底图区域和定制区域 |
| `param0.customize_template.customize_template_items.limit_rect_f.top` | Number | yes | 定制选择区域左上角 |
| `param0.customize_template.customize_template_items.limit_rect_f.left` | Number | yes | 定制选择区域左上角 |
| `param0.customize_template.customize_template_items.limit_rect_f.width` | Number | yes | 定制选择区域宽高 |
| `param0.customize_template.customize_template_items.limit_rect_f.height` | Number | yes | 定制选择区域宽高 |
| `param0.customize_template.customize_template_items.limit_rect_f.container_width` | Number | yes | 底图宽高，由开发者前端自定，长宽相等，仅表示示意图区域大小，不是真实图像大小。用于计算底图区域和定制区域 |
| `param0.customize_template.customize_template_items.max_size` | Number | yes | 大小限制 * text类型为字符数 * image类型为图片大小限制 单位 KB |
| `param0.customize_template.customize_template_items.type` | String | yes | 类型，如text、image |
| `param0.customize_template.customize_template_items.title` | String | yes | 标题，多语言 |
| `param0.customize_template.customize_template_items.order` | Number | yes | 序号 |
| `param0.customize_template.sku_id` | Number | yes | SKU ID |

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
| `result` | Object | yes | 结果 |
| `result.data` | Object | yes | 数据 |
| `result.data.customize_info_has_risk` | Boolean | yes | 定制内容是否有风险 |
| `result.data.customize_info_id` | Number | yes | 定制数据主键ID |
| `result.data.customize_info_expired` | Boolean | yes | 定制内容是否过期 false表示快照模板是最新版本模板，可基于当前定制内容做编辑和下单，true表示快照模板不是最新版本模板，此时不阻塞下单，但阻塞编辑保存，需查询最新模板重新填定制内容再保存。 定制内容是否已完成审核 |
| `result.data.customize_info_finish_audit` | Boolean | yes | 定制内容是否已完成审核 |
| `result.success` | Boolean | yes | 是否成功 |
| `result.error_code` | String | yes | 错误码 |
| `result.error_msg` | String | yes | 错误描述 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.customize.product.info.create' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051577286' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22customize_template%22%3A%7B%22customize_template_items%22%3A%5B%7B%22limit_rect_f%22%3A%7B%22container_height%22%3A%22600%22%2C%22top%22%3A%22186%22%2C%22left%22%3A%22165%22%2C%22width%22%3A%22185%22%2C%22container_width%22%3A%22600%22%2C%22height%22%3A%22185%22%7D%2C%22type%22%3A%22image%22%2C%22title%22%3A%22image+1%22%2C%22max_size%22%3A%223072%22%2C%22order%22%3A%221%22%7D%2C%7B%22limit_rect_f%22%3A%7B%22container_height%22%3A%22600%22%2C%22top%22%3A%22186%22%2C%22left%22%3A%22165%22%2C%22width%22%3A%22185%22%2C%22container_width%22%3A%22600%22%2C%22height%22%3A%22185%22%7D%2C%22type%22%3A%22image%22%2C%22title%22%3A%22image+1%22%2C%22max_size%22%3A%223072%22%2C%22order%22%3A%221%22%7D%5D%2C%22pic_height%22%3A%22600%22%2C%22item_id%22%3A%22123%22%2C%22customize_template_id%22%3A%221234%22%2C%22sku_id%22%3A%22123%22%2C%22pic_url%22%3A%22https%3A%2F%2Fxxx.jpeg%22%2C%22pic_width%22%3A%22600%22%7D%2C%22customize_info%22%3A%7B%22customize_info_items%22%3A%5B%7B%22content_value%22%3A%22hello%22%2C%22lint_text%22%3A%22Please%2Bupload%2Ba%2BJPEG%2Bor%2BPNG%2Bfile%2Bup%2Bto%2B3%2BMB.%22%2C%22content_sniping_url%22%3A%22https%3A%2F%2Fxxx.jpg%22%2C%22content_rect_f%22%3A%7B%22container_height%22%3A%22600%22%2C%22top%22%3A%220%22%2C%22left%22%3A%2247%22%2C%22width%22%3A%2287%22%2C%22container_width%22%3A%22600%22%2C%22height%22%3A%22185%22%7D%2C%22type%22%3A%22text%22%2C%22order%22%3A%221%22%7D%2C%7B%22content_value%22%3A%22hello%22%2C%22lint_text%22%3A%22Please%2Bupload%2Ba%2BJPEG%2Bor%2BPNG%2Bfile%2Bup%2Bto%2B3%2BMB.%22%2C%22content_sniping_url%22%3A%22https%3A%2F%2Fxxx.jpg%22%2C%22content_rect_f%22%3A%7B%22container_height%22%3A%22600%22%2C%22top%22%3A%220%22%2C%22left%22%3A%2247%22%2C%22width%22%3A%2287%22%2C%22container_width%22%3A%22600%22%2C%22height%22%3A%22185%22%7D%2C%22type%22%3A%22text%22%2C%22order%22%3A%221%22%7D%5D%2C%22customize_pic_url%22%3A%22https%3A%2F%2Fxx.png%22%2C%22snapshot_customize_template_id%22%3A%22123%22%2C%22customize_info_id%22%3A%2212345%22%7D%2C%22locale%22%3A%22en_US%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.info.create')
request.add_api_param('param0', '{\\"customize_template\\":{\\"customize_template_items\\":[{\\"limit_rect_f\\":{\\"container_height\\":\\"600\\",\\"top\\":\\"186\\",\\"left\\":\\"165\\",\\"width\\":\\"185\\",\\"container_width\\":\\"600\\",\\"height\\":\\"185\\"},\\"type\\":\\"image\\",\\"title\\":\\"image 1\\",\\"max_size\\":\\"3072\\",\\"order\\":\\"1\\"},{\\"limit_rect_f\\":{\\"container_height\\":\\"600\\",\\"top\\":\\"186\\",\\"left\\":\\"165\\",\\"width\\":\\"185\\",\\"container_width\\":\\"600\\",\\"height\\":\\"185\\"},\\"type\\":\\"image\\",\\"title\\":\\"image 1\\",\\"max_size\\":\\"3072\\",\\"order\\":\\"1\\"}],\\"pic_height\\":\\"600\\",\\"item_id\\":\\"123\\",\\"customize_template_id\\":\\"1234\\",\\"sku_id\\":\\"123\\",\\"pic_url\\":\\"https://xxx.jpeg\\",\\"pic_width\\":\\"600\\"},\\"customize_info\\":{\\"customize_info_items\\":[{\\"content_value\\":\\"hello\\",\\"lint_text\\":\\"Please+upload+a+JPEG+or+PNG+file+up+to+3+MB.\\",\\"content_sniping_url\\":\\"https://xxx.jpg\\",\\"content_rect_f\\":{\\"container_height\\":\\"600\\",\\"top\\":\\"0\\",\\"left\\":\\"47\\",\\"width\\":\\"87\\",\\"container_width\\":\\"600\\",\\"height\\":\\"185\\"},\\"type\\":\\"text\\",\\"order\\":\\"1\\"},{\\"content_value\\":\\"hello\\",\\"lint_text\\":\\"Please+upload+a+JPEG+or+PNG+file+up+to+3+MB.\\",\\"content_sniping_url\\":\\"https://xxx.jpg\\",\\"content_rect_f\\":{\\"container_height\\":\\"600\\",\\"top\\":\\"0\\",\\"left\\":\\"47\\",\\"width\\":\\"87\\",\\"container_width\\":\\"600\\",\\"height\\":\\"185\\"},\\"type\\":\\"text\\",\\"order\\":\\"1\\"}],\\"customize_pic_url\\":\\"https://xx.png\\",\\"snapshot_customize_template_id\\":\\"123\\",\\"customize_info_id\\":\\"12345\\"},\\"locale\\":\\"en_US\\"}')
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
 "customize_info_expired": "false",
 "customize_info_finish_audit": "false",
 "customize_info_has_risk": "false",
 "customize_info_id": "111"
 },
 "success": "true",
 "error_code": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
