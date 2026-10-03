# TBD

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1821

## Overview

TBD

- **Last modified**: 2025-04-16 17:32:56
- **Views**: 2830
- **Auth type**: 1
- **Path**: `aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `selected_property_value_list_json` | String | no | 已选择属性信息列表的JSON格式.重要: selected_property_value_list_json和selected_property_value_list二者不可同时为非空.例如传入了前者,后者传递空即可.本质上前者只是后者转为json的字符串格式. |
| `image_url` | String | yes | 商品主图URL |
| `category_list` | Object[] | no | 种类列表 |
| `category_list.category_name` | String | no | 种类名称 |
| `category_list.is_leaf` | Boolean | no | 是否叶子节点 |
| `category_list.category_id` | String | no | 种类ID |
| `tax_type` | String | yes | 固定传递DUTY |
| `hs_code` | String | yes | hsCode |
| `language` | String | yes | 多语言语种 |
| `selected_property_value_list` | Object[] | no | 已选择属性值列表 |
| `selected_property_value_list.multi_lang_property_name` | String | no | 属性名称_多语言 |
| `selected_property_value_list.value_id` | String | no | 属性值ID |
| `selected_property_value_list.property_name` | String | no | 属性名称 |
| `selected_property_value_list.value_name` | String | no | 属性值名称 |
| `selected_property_value_list.multi_lang_value_name` | String | no |  属性值名称_多语言 |
| `selected_property_value_list.property_id` | String | no | 属性ID |
| `source` | String | yes | 来源, 固定传递"ISV" |
| `title` | String | yes | 商品标题 |
| `extend_info` | Object | yes | 扩展信息 |
| `scene` | String | yes | 场景 |
| `item_id` | String | yes | 商品id |
| `category_list_json` | String | no | 种类列表的JSON格式,重要: category_list_json和category_list二者不可同时为非空.例如传入了前者,后者传递空即可.本质上前者只是后者转为json的字符串格式. |
| `seller_id` | Number | yes | 渠道seller id （可以在这个API中查询：global.seller.relation.query） |
| `element_map` | Object | yes | 商品属性信息(商品域调用传递) |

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
| `result` | Object | yes | TBD  |
| `result.data` | Object | yes | TBD |
| `result.data.hs_code` | String | yes | TBD |
| `result.data.property_list` | Object[] | yes | TBD |
| `result.data.property_list.multi_lang_property_name` | String | yes | TBD |
| `result.data.property_list.value_id` | String | yes | TBD |
| `result.data.property_list.property_name` | String | yes | TBD |
| `result.data.property_list.value_name` | String | yes | TBD |
| `result.data.property_list.multi_lang_value_name` | String | yes | TBD |
| `result.data.property_list.property_value_list` | Object[] | yes | TBD |
| `result.data.property_list.property_value_list.multi_lang_property_name` | String | yes | TBD |
| `result.data.property_list.property_value_list.value_id` | String | yes | TBD |
| `result.data.property_list.property_value_list.property_name` | String | yes | TBD |
| `result.data.property_list.property_value_list.value_name` | String | yes | TBD |
| `result.data.property_list.property_value_list.multi_lang_value_name` | String | yes | TBD |
| `result.data.property_list.property_value_list.property_id` | String | yes | TBD |
| `result.data.property_list.property_id` | String | yes | TBD |
| `result.data.unique_seq` | String | yes | TBD |
| `result.data.product_name_property` | Object | yes | TBD |
| `result.data.product_name_property.multi_lang_property_name` | String | yes | TBD |
| `result.data.product_name_property.value_id` | String | yes | TBD |
| `result.data.product_name_property.property_name` | String | yes | TBD |
| `result.data.product_name_property.value_name` | String | yes | TBD |
| `result.data.product_name_property.multi_lang_value_name` | String | yes | TBD |
| `result.data.product_name_property.property_value_list` | Object[] | yes | TBD |
| `result.data.product_name_property.property_value_list.multi_lang_property_name` | String | no | TBD |
| `result.data.product_name_property.property_value_list.value_id` | String | no | TBD |
| `result.data.product_name_property.property_value_list.property_name` | String | no | TBD |
| `result.data.product_name_property.property_value_list.value_name` | String | no | TBD |
| `result.data.product_name_property.property_value_list.multi_lang_value_name` | String | no | TBD |
| `result.data.product_name_property.property_value_list.property_id` | String | no | TBD |
| `result.data.product_name_property.property_id` | String | yes | TBD |
| `result.data.extend_info` | Object | yes | TBD |
| `result.data.language_name` | String | yes | TBD |
| `result.data.selected_property_valueList` | Object[] | no | TBD |
| `result.success` | Boolean | yes | TBD |
| `result.error_code` | String | yes | TBD |
| `result.error` | String | yes | TBD |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051574386' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'selected_property_value_list_json=null' \\
-d 'image_url=https%3A%2F%2Fae-pic-a1.aliexpress-media.com%2Fkf%2FSc26363bb4cd7461685020260dc3accb1h.jpg' \\
-d 'category_list=%5B%7B%22category_name%22%3A%22null%22%2C%22category_id%22%3A%22null%22%2C%22is_leaf%22%3A%22null%22%7D%5D' \\
-d 'tax_type=DUTY' \\
-d 'hs_code=2101112126' \\
-d 'language=zh_CN' \\
-d 'selected_property_value_list=%5B%7B%22multi_lang_value_name%22%3A%22null%22%2C%22multi_lang_property_name%22%3A%22null%22%2C%22value_id%22%3A%22null%22%2C%22value_name%22%3A%22null%22%2C%22property_id%22%3A%22null%22%2C%22property_name%22%3A%22null%22%7D%5D' \\
-d 'source=ISV' \\
-d 'title=jx+test+cn+and+not+cn' \\
-d 'extend_info=%7B%22title_non_english%22%3A%22false%22%7D' \\
-d 'scene=new_product' \\
-d 'item_id=1005008551953038' \\
-d 'category_list_json=%5B+++%7B+++++%22categoryId%22%3A+21%2C+++++%22categoryName%22%3A+%22Office+%26+School+Supplies%22%2C+++++%22isLeaf%22%3A+false+++%7D%2C+++%7B+++++%22categoryId%22%3A+100003155%2C+++++%22categoryName%22%3A+%22Notebooks+%26+Writing+Pads%22%2C+++++%22isLeaf%22%3A+false+++%7D%2C+++%7B+++++%22categoryId%22%3A+200001789%2C+++++%22categoryName%22%3A+%22Planners%22%2C+++++%22isLeaf%22%3A+true+++%7D+%5D' \\
-d 'seller_id=200042360' \\
-d 'element_map=%7B%22Brand+Name%22%3A%22NoEnName_Null%22%2C%22Hign-concerned+Chemical%22%3A%22None%22%2C%22Origin%22%3A%22Mainland+China%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.tax.hscode.queryRegulatoryAttributesInfoWithHsCode')
request.add_api_param('selected_property_value_list_json', 'null')
request.add_api_param('image_url', 'https://ae-pic-a1.aliexpress-media.com/kf/Sc26363bb4cd7461685020260dc3accb1h.jpg')
request.add_api_param('category_list', '[{\\"category_name\\":\\"null\\",\\"category_id\\":\\"null\\",\\"is_leaf\\":\\"null\\"}]')
request.add_api_param('tax_type', 'DUTY')
request.add_api_param('hs_code', '2101112126')
request.add_api_param('language', 'zh_CN')
request.add_api_param('selected_property_value_list', '[{\\"multi_lang_value_name\\":\\"null\\",\\"multi_lang_property_name\\":\\"null\\",\\"value_id\\":\\"null\\",\\"value_name\\":\\"null\\",\\"property_id\\":\\"null\\",\\"property_name\\":\\"null\\"}]')
request.add_api_param('source', 'ISV')
request.add_api_param('title', 'jx test cn and not cn')
request.add_api_param('extend_info', '{\\"title_non_english\\":\\"false\\"}')
request.add_api_param('scene', 'new_product')
request.add_api_param('item_id', '1005008551953038')
request.add_api_param('category_list_json', '[ { \\"categoryId\\": 21, \\"categoryName\\": \\"Office & School Supplies\\", \\"isLeaf\\": false }, { \\"categoryId\\": 100003155, \\"categoryName\\": \\"Notebooks & Writing Pads\\", \\"isLeaf\\": false }, { \\"categoryId\\": 200001789, \\"categoryName\\": \\"Planners\\", \\"isLeaf\\": true } ]')
request.add_api_param('seller_id', '200042360')
request.add_api_param('element_map', '{\\"Brand Name\\":\\"NoEnName_Null\\",\\"Hign-concerned Chemical\\":\\"None\\",\\"Origin\\":\\"Mainland China\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "property_list": [
 {
 "multi_lang_value_name": "null",
 "multi_lang_property_name": "适用对象",
 "value_id": "null",
 "property_value_list": [
 {
 "multi_lang_value_name": "成人",
 "multi_lang_property_name": "null",
 "value_id": "3060",
 "value_name": "adult",
 "property_id": "null",
 "property_name": "null"
 }
 ],
 "value_name": "null",
 "property_id": "812",
 "property_name": "Applicable Target"
 }
 ],
 "product_name_property": {
 "multi_lang_value_name": "null",
 "multi_lang_property_name": "null",
 "value_id": "null",
 "property_value_list": [
 {
 "multi_lang_value_name": "null",
 "multi_lang_property_name": "null",
 "value_id": "null",
 "value_name": "null",
 "property_id": "null",
 "property_name": "null"
 }
 ],
 "value_name": "null",
 "property_id": "null",
 "property_name": "null"
 },
 "unique_seq": "null",
 "language_name": "zh_CN",
 "selected_property_valueList": [],
 "hs_code": "null"
 },
 "success": "true",
 "error_code": "null",
 "error": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
