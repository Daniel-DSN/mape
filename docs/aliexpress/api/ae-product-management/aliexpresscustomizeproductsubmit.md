# aliexpress.customize.product.submit

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1781

## Overview

提交商品定制信息

- **Last modified**: 2025-02-13 17:16:06
- **Views**: 2081
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.submit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param1` | Object | yes |  |
| `param1.customize_dto` | Object | yes | 定制信息 |
| `param1.customize_dto.period` | Number | yes | 定制周期 |
| `param1.customize_dto.sku_list` | Object[] | yes | sku列表 |
| `param1.customize_dto.sku_list.cus_parts` | Object[] | yes | 定制项 |
| `param1.customize_dto.sku_list.cus_parts.text_max_count` | Number | no | 定制文字最大限制数 |
| `param1.customize_dto.sku_list.cus_parts.zone` | Object | no | 定制区域 |
| `param1.customize_dto.sku_list.cus_parts.zone.top` | Number | no | 左上角坐标 |
| `param1.customize_dto.sku_list.cus_parts.zone.left` | Number | no | 左上角坐标 |
| `param1.customize_dto.sku_list.cus_parts.zone.width` | Number | no | 宽 |
| `param1.customize_dto.sku_list.cus_parts.zone.height` | Number | no | 高 |
| `param1.customize_dto.sku_list.cus_parts.material_list` | String[] | no | 材质列表（定制类型为材质） |
| `param1.customize_dto.sku_list.cus_parts.specs_list` | String[] | no | 规格列表（定制类型为规格） |
| `param1.customize_dto.sku_list.cus_parts.title` | String | yes | 定制标题 |
| `param1.customize_dto.sku_list.cus_parts.type` | String | yes | 定制类型（文本：text、图片：image、规格：specs、材质：material） |
| `param1.customize_dto.sku_list.cus_parts.font_dTO_list` | Object[] | no | 字体列表 |
| `param1.customize_dto.sku_list.cus_parts.font_dTO_list.value` | String | no | 字体值 |
| `param1.customize_dto.sku_list.cus_parts.order` | Number | yes | 定制顺序（1-6） |
| `param1.customize_dto.sku_list.cus_parts.color_list` | Object[] | no | 颜色列表 |
| `param1.customize_dto.sku_list.cus_parts.color_list.rgb` | String | no | 颜色rgb |
| `param1.customize_dto.sku_list.cus_parts.color_list.value` | String | no | 颜色16进制值 |
| `param1.customize_dto.sku_list.background_image` | String | yes | 背景图（图片银行获取） |
| `param1.customize_dto.sku_list.generate_image` | String | no | 合成图（由对应的背景图和蒙版图生成） |
| `param1.customize_dto.sku_list.sku_id` | String | yes | skuID |
| `param1.customize_dto.sku_list.mask_image` | String | no | 蒙版图（图片银行获取） |
| `param1.customize_dto.product_id` | Number | yes | 商品ID |
| `param1.customize_dto.cus_product_form` | String | yes | 定制类型（标准定制：with_pic_cus_product、非标准定制：no_pic_cus_product） |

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
| `result` | Object | yes |  |
| `result.success` | Boolean | yes | 是否成功 |
| `result.model` | Object | yes | 商品ID |
| `result.msg_info` | String | yes | 错误信息 |
| `result.msg_code` | String | yes | 错误码 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.customize.product.submit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051554116' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param1=%7B%22customize_dto%22%3A%7B%22period%22%3A%221%22%2C%22sku_list%22%3A%5B%7B%22background_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22cus_parts%22%3A%5B%7B%22color_list%22%3A%5B%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%2C%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%5D%2C%22zone%22%3A%7B%22top%22%3A%2210%22%2C%22left%22%3A%2210%22%2C%22width%22%3A%2210%22%2C%22height%22%3A%2210%22%7D%2C%22font_dTO_list%22%3A%5B%7B%22value%22%3A%22Exo2-Regular%22%7D%2C%7B%22value%22%3A%22Exo2-Regular%22%7D%5D%2C%22material_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22title%22%3A%22test+title%22%2C%22type%22%3A%22text%22%2C%22specs_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22text_max_count%22%3A%2210%22%2C%22order%22%3A%221%22%7D%2C%7B%22color_list%22%3A%5B%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%2C%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%5D%2C%22zone%22%3A%7B%22top%22%3A%2210%22%2C%22left%22%3A%2210%22%2C%22width%22%3A%2210%22%2C%22height%22%3A%2210%22%7D%2C%22font_dTO_list%22%3A%5B%7B%22value%22%3A%22Exo2-Regular%22%7D%2C%7B%22value%22%3A%22Exo2-Regular%22%7D%5D%2C%22material_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22title%22%3A%22test+title%22%2C%22type%22%3A%22text%22%2C%22specs_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22text_max_count%22%3A%2210%22%2C%22order%22%3A%221%22%7D%5D%2C%22mask_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22generate_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22sku_id%22%3A%22123%22%7D%2C%7B%22background_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22cus_parts%22%3A%5B%7B%22color_list%22%3A%5B%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%2C%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%5D%2C%22zone%22%3A%7B%22top%22%3A%2210%22%2C%22left%22%3A%2210%22%2C%22width%22%3A%2210%22%2C%22height%22%3A%2210%22%7D%2C%22font_dTO_list%22%3A%5B%7B%22value%22%3A%22Exo2-Regular%22%7D%2C%7B%22value%22%3A%22Exo2-Regular%22%7D%5D%2C%22material_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22title%22%3A%22test+title%22%2C%22type%22%3A%22text%22%2C%22specs_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22text_max_count%22%3A%2210%22%2C%22order%22%3A%221%22%7D%2C%7B%22color_list%22%3A%5B%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%2C%7B%22rgb%22%3A%22255%2C215%2C0%22%2C%22value%22%3A%22%23FFD700%22%7D%5D%2C%22zone%22%3A%7B%22top%22%3A%2210%22%2C%22left%22%3A%2210%22%2C%22width%22%3A%2210%22%2C%22height%22%3A%2210%22%7D%2C%22font_dTO_list%22%3A%5B%7B%22value%22%3A%22Exo2-Regular%22%7D%2C%7B%22value%22%3A%22Exo2-Regular%22%7D%5D%2C%22material_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22title%22%3A%22test+title%22%2C%22type%22%3A%22text%22%2C%22specs_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22text_max_count%22%3A%2210%22%2C%22order%22%3A%221%22%7D%5D%2C%22mask_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22generate_image%22%3A%22true+https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxxx.jpg%22%2C%22sku_id%22%3A%22123%22%7D%5D%2C%22cus_product_form%22%3A%22with_pic_cus_product%22%2C%22product_id%22%3A%221005007245224871%22%7D%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.submit')
request.add_api_param('param1', '{\\"customize_dto\\":{\\"period\\":\\"1\\",\\"sku_list\\":[{\\"background_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"cus_parts\\":[{\\"color_list\\":[{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"},{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"}],\\"zone\\":{\\"top\\":\\"10\\",\\"left\\":\\"10\\",\\"width\\":\\"10\\",\\"height\\":\\"10\\"},\\"font_dTO_list\\":[{\\"value\\":\\"Exo2-Regular\\"},{\\"value\\":\\"Exo2-Regular\\"}],\\"material_list\\":[\\"[]\\",\\"[]\\"],\\"title\\":\\"test title\\",\\"type\\":\\"text\\",\\"specs_list\\":[\\"[]\\",\\"[]\\"],\\"text_max_count\\":\\"10\\",\\"order\\":\\"1\\"},{\\"color_list\\":[{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"},{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"}],\\"zone\\":{\\"top\\":\\"10\\",\\"left\\":\\"10\\",\\"width\\":\\"10\\",\\"height\\":\\"10\\"},\\"font_dTO_list\\":[{\\"value\\":\\"Exo2-Regular\\"},{\\"value\\":\\"Exo2-Regular\\"}],\\"material_list\\":[\\"[]\\",\\"[]\\"],\\"title\\":\\"test title\\",\\"type\\":\\"text\\",\\"specs_list\\":[\\"[]\\",\\"[]\\"],\\"text_max_count\\":\\"10\\",\\"order\\":\\"1\\"}],\\"mask_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"generate_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"sku_id\\":\\"123\\"},{\\"background_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"cus_parts\\":[{\\"color_list\\":[{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"},{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"}],\\"zone\\":{\\"top\\":\\"10\\",\\"left\\":\\"10\\",\\"width\\":\\"10\\",\\"height\\":\\"10\\"},\\"font_dTO_list\\":[{\\"value\\":\\"Exo2-Regular\\"},{\\"value\\":\\"Exo2-Regular\\"}],\\"material_list\\":[\\"[]\\",\\"[]\\"],\\"title\\":\\"test title\\",\\"type\\":\\"text\\",\\"specs_list\\":[\\"[]\\",\\"[]\\"],\\"text_max_count\\":\\"10\\",\\"order\\":\\"1\\"},{\\"color_list\\":[{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"},{\\"rgb\\":\\"255,215,0\\",\\"value\\":\\"#FFD700\\"}],\\"zone\\":{\\"top\\":\\"10\\",\\"left\\":\\"10\\",\\"width\\":\\"10\\",\\"height\\":\\"10\\"},\\"font_dTO_list\\":[{\\"value\\":\\"Exo2-Regular\\"},{\\"value\\":\\"Exo2-Regular\\"}],\\"material_list\\":[\\"[]\\",\\"[]\\"],\\"title\\":\\"test title\\",\\"type\\":\\"text\\",\\"specs_list\\":[\\"[]\\",\\"[]\\"],\\"text_max_count\\":\\"10\\",\\"order\\":\\"1\\"}],\\"mask_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"generate_image\\":\\"true https://ae01.alicdn.com/kf/xxx.jpg\\",\\"sku_id\\":\\"123\\"}],\\"cus_product_form\\":\\"with_pic_cus_product\\",\\"product_id\\":\\"1005007245224871\\"}}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg_code": "msg_code",
 "success": "true",
 "msg_info": "msg_info",
 "model": {}
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
