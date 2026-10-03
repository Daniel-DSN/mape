# query qualifications by category

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 1017

## Overview

query qualifications by category

- **Last modified**: 2022-08-31 20:14:07
- **Views**: 8450
- **Auth type**: 1
- **Path**: `aliexpress.category.qualifications.list`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `category_id` | Number | yes | 类目id |
| `local` | String | no | 多语言语种标记 。zh_CN ：中文 ja_JP ： 日本日语 ko_KR：韩国韩语 tr_TR：土耳其土耳其语 nl_NL：荷兰荷兰语 pl_PL：波兰波兰语 ru_RU：俄国俄语 fr_FR：法国法语 en_US：美国英语 th_TH：泰国泰语 de_DE：德国德语 es_ES：西班牙西班牙语 |
| `channel_seller_id` | Number | no | channel seller id |
| `product_id` | Number | no | Product ID: provide either product_id or custom_property. |
| `custom_property` | Object | no | Configurable Parameters for Full Qualification Query Request |
| `custom_property.product_id` | Number | no | Product Id |
| `custom_property.channel_seller_id` | Number | no | Channel Seller Id |
| `custom_property.title` | String | no | Product English Title |
| `custom_property.properties` | Object | no | Map of Attribute Items to Attribute Values |
| `custom_property.ship_to_country` | String[] | no | List of countries where the product is actually sold; qualifications not applicable to these countries will not be returned. |
| `custom_property.seller_register_country` | String | no | Seller's registered country (2-letter country code) |
| `custom_property.business_type` | String | no | Product business type (self-operated: self, fully managed: fullyManaged, semi-hosted: semiHosted, overseas hosting: overseasHosting, POP: pop) |
| `custom_property.first_publish_time` | Number | no | Millisecond timestamp of the product's initial release time: use the current call time for new listings, and the product's original first-release time for edits. |
| `custom_property.semi_hosted_country` | String[] | no | List of countries where the product is enrolled in semi-hosted mode; can be empty for non-semi-hosted products. |
| `custom_property.region_saleable_condition` | Object | no | List of countries where the seller has applied to sell; qualifications for countries marked as false will not be returned. |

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
| `qualification_module_list` | Object[] | yes | Qualification Information |
| `qualification_module_list.label` | String | yes | Qualification Information Name |
| `qualification_module_list.type` | String | yes | Qualification information type: "image","text" |
| `qualification_module_list.key` | String | yes | Qualification information Key |
| `qualification_module_list.tips` | String | yes | Qualification Information Description |
| `qualification_module_list.required` | Boolean | yes | Is this field required |
| `qualification_module_list.parentName` | String | no | Parent qualification information Key |
| `qualification_module_list.countryCode` | String | no | Country Code |
| `support` | Boolean | yes | Does the current category require uploading qualification information |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.category.qualifications.list?timestamp=1791051597767&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&category_id=200001426&local=zh_CN&channel_seller_id=26710008&product_id=1005012386744324&custom_property=%7B%22seller_register_country%22%3A%22%5C%22CN%5C%22%22%2C%22region_saleable_condition%22%3A%7B%22DE%22%3Atrue%2C%22UK%22%3Atrue%7D%2C%22product_id%22%3A%221005012386744324%22%2C%22business_type%22%3A%22%5C%22fullyManaged%5C%22%22%2C%22first_publish_time%22%3A%221717020845123%22%2C%22channel_seller_id%22%3A%222678881002%22%2C%22title%22%3A%22%5C%22Do+not+Modify+the+Price-01+Test%5C%22%22%2C%22ship_to_country%22%3A%5B%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%2C%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%5D%2C%22properties%22%3A%7B%22277%22%3A%5B33%2C44%5D%2C%22366%22%3A%5B11%2C22%5D%7D%2C%22semi_hosted_country%22%3A%5B%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%2C%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%5D%7D'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.category.qualifications.list','GET')
request.add_api_param('category_id', '200001426')
request.add_api_param('local', 'zh_CN')
request.add_api_param('channel_seller_id', '26710008')
request.add_api_param('product_id', '1005012386744324')
request.add_api_param('custom_property', '{\\"seller_register_country\\":\\"\\\\\\"CN\\\\\\"\\",\\"region_saleable_condition\\":{\\"DE\\":true,\\"UK\\":true},\\"product_id\\":\\"1005012386744324\\",\\"business_type\\":\\"\\\\\\"fullyManaged\\\\\\"\\",\\"first_publish_time\\":\\"1717020845123\\",\\"channel_seller_id\\":\\"2678881002\\",\\"title\\":\\"\\\\\\"Do not Modify the Price-01 Test\\\\\\"\\",\\"ship_to_country\\":[\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\",\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\"],\\"properties\\":{\\"277\\":[33,44],\\"366\\":[11,22]},\\"semi_hosted_country\\":[\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\",\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\"]}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "support": "true",
 "request_id": "0ba2887315178178017221014",
 "qualification_module_list": [
 {
 "parentName": "EU_GPSR_label",
 "countryCode": "KR",
 "label": "CE认证",
 "type": "image",
 "key": "item_EU_CE_certificate",
 "tips": "宣称FFP1/2/3等级或销往欧盟市场的防护口罩必填，图片需小于3M",
 "required": "false"
 }
 ]
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `ProviderRPCThreadFull` | The request has failed due to provider's rpc thread pool is full | The service thread is full,please try again |
| `UnsupportedParamMapping` | 网关将请求参数映射为后端接口入参时类型不匹配，请求未被业务逻辑处理 | 1. Verify every request parameter against the API documentation: use exact parameter names (case-sensitive), pass numeric values as plain numbers without quotes or spaces, pass object/array values as valid JSON strings, and remove any parameters not defined in the doc, then retry. 2. If the error persists with fully compliant parameters, send the request_id and the full request payload to platform technical support so the parameter mapping of this API can be corrected on the service side. |
