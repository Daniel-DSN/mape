# save customize template

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1958

## Overview

save customize template

- **Last modified**: 2025-09-09 16:17:43
- **Views**: 1699
- **Auth type**: 1
- **Path**: `aliexpress.product.customize.template.save`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `components` | Object[] | no | 定制组件，不用填，这里做结构示意，把components转JSONString填到content中 |
| `components.out_biz_id` | String | no | 外部业务ID |
| `components.src` | String | no | 预览图 |
| `components.remark` | String | no | 定制项备注 |
| `components.type` | String | no | 定制项类型，preview： 预览组件，text：文本组件，image-upload：图片上传组件，select-text： 单选组件-文本，select-font： 单选组件-字体，select-color： 单选组件-颜色，select-image： 单选组件-图片 |
| `components.template_id` | String | no | 关联的设计模板ID |
| `components.layer_id` | String | no | 关联的设计模板图层ID |
| `components.template_name` | String | no | 关联的设计模板名称 |
| `components.children` | Object[] | no | 定制项子项，image-upload类型会有 |
| `components.children.out_biz_id` | String | no |  关联的设计模板业务ID |
| `components.children.layer_id` | String | no | 关联的设计模板图层ID |
| `components.children.template_name` | String | no |  关联的设计模板名称 |
| `components.children.src` | String | no | 预览图 |
| `components.children.id` | String | no | 子项ID |
| `components.children.layer_name` | String | no |  关联的设计模板图层名称 |
| `components.children.template_id` | String | no | 关联的设计模板ID |
| `components.children.value` | String | no | 定制项值 |
| `components.name` | String | no | 定制项名称 |
| `components.options` | Object[] | no | 定制项选项,枚举值列表（仅select-xxx组件需要） |
| `components.options.id` | String | no | 定制项选项id |
| `components.options.value` | String | no | 定制项选项值 |
| `components.attributes` | Object | no | 定制项扩展属性 |
| `components.id` | String | no | 定制项ID |
| `components.layer_name` | String | no | 关联的设计模板图层名称 |
| `components.value` | String | no | 定制项值 |
| `preview_url` | String | no | 定制模板预览图 |
| `name` | String | no | 定制模板名称 |
| `main_id` | Number | no | 定制模板主ID |
| `locale` | String | no | 语言_国家 |
| `content` | String | no | 定制模板内容 |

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
| `result.data.last_modified_time` | Number | yes | 修改时间 |
| `result.data.preview_url` | String | yes | 预览图 |
| `result.data.name` | String | yes | 模板名称 |
| `result.data.sub_id` | String | yes | 模板快照ID |
| `result.data.main_id` | String | yes | 模板主ID |
| `result.success` | Boolean | yes | 是否成功 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.customize.template.save' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051552246' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'components=%5B%7B%22src%22%3A%22https%3A%2F%2Fxxx.png%22%2C%22out_biz_id%22%3A%22123%22%2C%22remark%22%3A%22%E5%A4%87%E6%B3%A8%22%2C%22type%22%3A%22preview%22%2C%22template_name%22%3A%22%E6%A8%A1%E6%9D%BF1%22%2C%22layer_id%22%3A%22123%22%2C%22children%22%3A%5B%7B%22template_name%22%3A%22%E8%AE%BE%E8%AE%A1%E6%A8%A1%E6%9D%BF%E5%90%8D%22%2C%22layer_id%22%3A%22123%22%2C%22src%22%3A%22https%3A%2F%2Fxxx.png%22%2C%22out_biz_id%22%3A%22123%22%2C%22template_id%22%3A%22123%22%2C%22id%22%3A%22123%22%2C%22layer_name%22%3A%22%E6%96%87%E6%9C%AC+1%22%2C%22value%22%3A%22%7B%7D%22%7D%2C%7B%22template_name%22%3A%22%E8%AE%BE%E8%AE%A1%E6%A8%A1%E6%9D%BF%E5%90%8D%22%2C%22layer_id%22%3A%22123%22%2C%22src%22%3A%22https%3A%2F%2Fxxx.png%22%2C%22out_biz_id%22%3A%22123%22%2C%22template_id%22%3A%22123%22%2C%22id%22%3A%22123%22%2C%22layer_name%22%3A%22%E6%96%87%E6%9C%AC+1%22%2C%22value%22%3A%22%7B%7D%22%7D%5D%2C%22name%22%3A%22%E5%90%8D%E7%A7%B0%22%2C%22options%22%3A%5B%7B%22id%22%3A%22123%22%2C%22value%22%3A%22json+string%22%7D%2C%7B%22id%22%3A%22123%22%2C%22value%22%3A%22json+string%22%7D%5D%2C%22template_id%22%3A%22123%22%2C%22attributes%22%3A%7B%7D%2C%22id%22%3A%22123%22%2C%22layer_name%22%3A%22%E5%9B%BE%E7%89%871%22%2C%22value%22%3A%22value%22%7D%5D' \\
-d 'preview_url=https%3A%2F%2Fae01.alicdn.com%2Fkf%2Fxx.png' \\
-d 'name=%E6%A8%A1%E6%9D%BF%E5%90%8D' \\
-d 'main_id=123' \\
-d 'locale=en_US' \\
-d 'content=json+string' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.customize.template.save')
request.add_api_param('components', '[{\\"src\\":\\"https://xxx.png\\",\\"out_biz_id\\":\\"123\\",\\"remark\\":\\"\备\注\\",\\"type\\":\\"preview\\",\\"template_name\\":\\"\模\板1\\",\\"layer_id\\":\\"123\\",\\"children\\":[{\\"template_name\\":\\"\设\计\模\板\名\\",\\"layer_id\\":\\"123\\",\\"src\\":\\"https://xxx.png\\",\\"out_biz_id\\":\\"123\\",\\"template_id\\":\\"123\\",\\"id\\":\\"123\\",\\"layer_name\\":\\"\文\本 1\\",\\"value\\":\\"{}\\"},{\\"template_name\\":\\"\设\计\模\板\名\\",\\"layer_id\\":\\"123\\",\\"src\\":\\"https://xxx.png\\",\\"out_biz_id\\":\\"123\\",\\"template_id\\":\\"123\\",\\"id\\":\\"123\\",\\"layer_name\\":\\"\文\本 1\\",\\"value\\":\\"{}\\"}],\\"name\\":\\"\名\称\\",\\"options\\":[{\\"id\\":\\"123\\",\\"value\\":\\"json string\\"},{\\"id\\":\\"123\\",\\"value\\":\\"json string\\"}],\\"template_id\\":\\"123\\",\\"attributes\\":{},\\"id\\":\\"123\\",\\"layer_name\\":\\"\图\片1\\",\\"value\\":\\"value\\"}]')
request.add_api_param('preview_url', 'https://ae01.alicdn.com/kf/xx.png')
request.add_api_param('name', '\模\板\名')
request.add_api_param('main_id', '123')
request.add_api_param('locale', 'en_US')
request.add_api_param('content', 'json string')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "last_modified_time": "1756452608287",
 "preview_url": "https://ae01.alicdn.com/kf/xxx.png",
 "sub_id": "123",
 "name": "test",
 "main_id": "123"
 },
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
