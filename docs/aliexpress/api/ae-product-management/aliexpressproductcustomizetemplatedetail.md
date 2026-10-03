# query customize template detail

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1963

## Overview

query customize template detail

- **Last modified**: 2025-09-10 11:33:52
- **Views**: 1103
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.template.detail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `main_template_id` | Number | yes | 定制模板主ID |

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
| `result.data.components` | Object[] | yes | 组件list |
| `result.data.components.layer_name` | String | no | 关联的设计模板图层名称 |
| `result.data.components.attributes` | String | no | 不同定制项类型的attributes不同。image-upload：{"cutOut":true,"aiMaterial":true,"backgroundRemoval":true}。text：{"maxLength":40} |
| `result.data.components.options` | Object[] | no | 下拉选项类型有值 |
| `result.data.components.options.id` | String | no | 由ISV自定义，保证id唯一 |
| `result.data.components.options.value` | String | no | 不同类型的值不一样。select-text： "{\\"text\\":\\"值\\"}"" select-font： "{\\"fontFamily\\":\\"Airfool\\",\\"fontId\\":\\"6a8a1f2c-7887-4df9-8afe-c1e77ccbd562\\",\\"src\\":\\"https://ae-pic-a1.aliexpress-media.com/kf/S2035657dfc924ee3bce6ff3b2bfb02d7s.otf\\",\\"name\\":\\"Airfool\\",\\"fontStyle\\":\\"Regular\\",\\"pcThumbnail\\":\\"https://ae-pic-a1.aliexpress-media.com/kf/S13cc40b16d654120aca5beb414ea37426.svg\\"}" select-color： "{\\"color\\":\\"#e97878\\"}" select-image： "{\\"name\\":\\"511R08A1761X3389_E01.JPEG\\",\\"src\\":\\"https://ae01.alicdn.com/kf/Sd25a7690f6b045ff9445f59f4faf614ar.jpeg\\",\\"width\\":1125,\\"height\\":1125}" |
| `result.data.components.out_biz_id` | String | yes | 关联的设计模板的业务ID |
| `result.data.components.src` | String | yes | 原始预览图 |
| `result.data.components.template_name` | String | yes | 设计模板名称 |
| `result.data.components.children` | Object[] | yes | 定制项子项 |
| `result.data.components.children.out_biz_id` | String | yes | 关联的设计模板的业务ID |
| `result.data.components.children.layer_id` | String | yes | 关联的设计模板图层ID |
| `result.data.components.children.src` | String | yes | 预览图 |
| `result.data.components.children.layer_name` | String | yes | 关联的设计模板图层名称 |
| `result.data.components.children.template_id` | String | yes | 关联的设计模板ID |
| `result.data.components.name` | String | yes | 定制项名称 |
| `result.data.components.id` | String | yes | 定制项ID |
| `result.data.components.template_id` | String | yes | 关联的设计模板ID |
| `result.data.components.type` | String | yes | 定制项类型。preview： 预览组件； text：文本组件； image-upload：图片上传组件； select-text： 单选组件-文本；select-font： 单选组件-字体； select-color： 单选组件-颜色； select-image： 单选组件-图片 |
| `result.data.components.remark` | String | no | 备注 |
| `result.data.components.layer_id` | String | no | 关联的设计模板图层ID |
| `result.data.last_modified_time` | Number | yes | 修改时间 |
| `result.data.preview_url` | String | yes | 定制模板预览图 |
| `result.data.name` | String | yes | 定制模板名称 |
| `result.data.design_templates` | Object[] | yes | 设计模板 |
| `result.data.design_templates.content` | String | no | 同设计模板的content |
| `result.data.design_templates.out_biz_id` | String | yes | 设计模板 外部业务ID |
| `result.data.design_templates.deleted` | Boolean | yes | 设计模板 是否删除 |
| `result.data.design_templates.expired` | Boolean | yes | 设计模板 是否过期 |
| `result.data.design_templates.last_modified_time` | Number | yes | 设计模板 修改时间 |
| `result.data.design_templates.preview_url` | String | yes | 设计模板 预览图 |
| `result.data.design_templates.name` | String | yes | 设计模板名称 |
| `result.data.design_templates.detail_url` | String | yes | 设计模板 详情URL |
| `result.data.design_templates.id` | String | yes | 设计模版ID |
| `result.data.sub_id` | String | yes | 定制模板快照ID |
| `result.data.main_id` | String | yes | 定制模板主ID |
| `result.success` | Boolean | yes | 是否成功 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.template.detail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051556682' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'main_template_id=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.template.detail')
request.add_api_param('main_template_id', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "design_templates": [
 {
 "detail_url": "https://csp.aliexpress.com/xxx",
 "deleted": "false",
 "expired": "false",
 "last_modified_time": "1756448408663",
 "preview_url": "https://xxx.png",
 "name": "名称",
 "out_biz_id": "123",
 "id": "123",
 "content": "{}"
 }
 ],
 "components": [
 {
 "src": "https://xxx.png",
 "out_biz_id": "123",
 "remark": "remark",
 "type": "preview",
 "template_name": "设计模板1",
 "layer_id": "123",
 "children": [
 {
 "layer_id": "123",
 "src": "https://xxx.png",
 "out_biz_id": "123",
 "template_id": "123",
 "layer_name": "图片 2"
 }
 ],
 "options": [
 {
 "id": "uuid",
 "value": "{\\\\\\"color\\\\\\":\\\\\\"#e97878\\\\\\"}"
 }
 ],
 "name": "预览",
 "attributes": "{ \\"cutOut\\" : true, \\"aiMaterial\\" : true, \\"backgroundRemoval\\" : true }",
 "template_id": "123",
 "id": "123",
 "layer_name": "元素1"
 }
 ],
 "last_modified_time": "1756790888568",
 "preview_url": "https://xxx.png",
 "sub_id": "123",
 "name": "名称",
 "main_id": "123"
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
