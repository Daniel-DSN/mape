# aliexpress.customize.product.detail

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1782

## Overview

查询单个商品定制信息

- **Last modified**: 2025-02-13 17:17:20
- **Views**: 1813
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.detail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param1` | Object | yes | 入参 |
| `param1.product_id` | Number | yes | 商品ID |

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
| `result.model` | Object | yes | 返回数据 |
| `result.model.period` | Number | yes | 定制周期 |
| `result.model.sku_list` | Object[] | yes | sku定制列表 |
| `result.model.sku_list.background_image` | String | yes | 背景图 |
| `result.model.sku_list.cus_parts` | Object[] | yes | 定制项 |
| `result.model.sku_list.cus_parts.zone` | Object | yes | 定制区域 |
| `result.model.sku_list.cus_parts.zone.top` | Number | yes | 左上角坐标 |
| `result.model.sku_list.cus_parts.zone.left` | Number | yes | 左上角坐标 |
| `result.model.sku_list.cus_parts.zone.width` | Number | yes | 宽 |
| `result.model.sku_list.cus_parts.zone.height` | Number | yes | 高 |
| `result.model.sku_list.cus_parts.title` | String | yes | 定制标题 |
| `result.model.sku_list.cus_parts.type` | String | yes | 定制类型 |
| `result.model.sku_list.cus_parts.text_max_count` | Number | yes | 最大文字数 |
| `result.model.sku_list.cus_parts.order` | Number | yes | 定制顺序（1-6） |
| `result.model.sku_list.cus_parts.font_dTO_list` | String | no | 字体列表（定制类型为文本） |
| `result.model.sku_list.cus_parts.color_list` | String | no | 颜色列表（定制类型为文本 |
| `result.model.sku_list.cus_parts.specs_list` | String | no | 规格列表（定制类型为规格） |
| `result.model.sku_list.cus_parts.material_list` | String | no | 材质列表（定制类型为材质） |
| `result.model.sku_list.mask_image` | String | no | 蒙版图 |
| `result.model.sku_list.generate_image` | String | no | 合成图 |
| `result.model.sku_list.sku_id` | String | no | skuID |
| `result.model.sku_list.main_template_id` | Number | no | 定制模版主id |
| `result.model.sku_list.sub_template_id` | Number | no | 定制模版子id |
| `result.model.product_id` | Number | yes | 商品ID |
| `result.model.audit_status` | String | yes | 审核状态 |
| `result.model.cus_product_form` | String | no | 定制类型 |
| `result.model.product_type` | String | no | 商品类型 |
| `result.msg_info` | String | no | 错误信息 |
| `result.msg_code` | String | no | 错误码 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.customize.product.detail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051555155' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param1=%7B%22product_id%22%3A%221005008444690617%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.detail')
request.add_api_param('param1', '{\\"product_id\\":\\"1005008444690617\\"}')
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
 "msg_info": " msg_info",
 "model": {
 "period": "11",
 "product_type": "pop",
 "sku_list": [
 {
 "background_image": "https://ae01.alicdn.com/kf/S6c4a833153d74c1f8a2d857f155e2d69S.jpeg",
 "main_template_id": "100000031001360",
 "cus_parts": [
 {
 "color_list": "[{\\"label\\":\\"Exo2-Regular\\",\\"value\\":\\"Exo2-Regular\\"}]",
 "zone": {
 "top": "10",
 "left": "10",
 "width": "162",
 "height": "162"
 },
 "font_dTO_list": "[{\\"label\\":\\"Exo2-Regular\\",\\"value\\":\\"Exo2-Regular\\"}]",
 "material_list": "[material1, material2]",
 "title": "12",
 "type": "text",
 "specs_list": "[specs1, specs2]",
 "text_max_count": "22",
 "order": "1"
 }
 ],
 "mask_image": "https://ae01.alicdn.com/kf/Sd8cf22f523c04c0595fd4811b96ee243p.png",
 "generate_image": "https://ae01.alicdn.com/kf/Sfe1495863ca84543804775321064f79aR.png",
 "sku_id": "123",
 "sub_template_id": "10000071001360"
 }
 ],
 "cus_product_form": "with_pic_cus_product",
 "product_id": "1005007353387194",
 "audit_status": "pass"
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
