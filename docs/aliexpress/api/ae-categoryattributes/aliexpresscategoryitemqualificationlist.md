# Product qualification information

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 1747

## Overview

Used to query product qualification information

- **Last modified**: 2024-11-26 13:00:21
- **Views**: 4613
- **Auth type**: 1
- **Path**: `aliexpress.category.itemQualification.list`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `category_id` | Number | yes | Category ID |
| `local` | String | no | Multilingual language tags. zh_CN: Chinese ja_JP: Japanese ko_KR: Korean tr_TR: Turkish nl_NL: Dutch pl_PL: Polish ru_RU: Russian fr_FR: French en_US: American English th_TH: Thai de_DE: German es_ES: Spanish |
| `channel_seller_id` | Number | no | Channel Seller Id |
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
| `custom_property.semi_hosted_country` | String[] | no | List of countries where the product is enrolled in semi-hosted mode |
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
| `timeStamp` | String | no | Timestamp |
| `success` | Boolean | no | Is the access successful |
| `qualification_module_list` | Object[] | no | Qualification Information |
| `qualification_module_list.label` | String | no | Qualification Information Name |
| `qualification_module_list.type` | String | no | Qualification information type: "image","text" |
| `qualification_module_list.key` | String | no | Qualification information Key |
| `qualification_module_list.tips` | String | no | Qualification Information Description |
| `qualification_module_list.countryCode` | String | no | Country Code |
| `qualification_module_list.required` | Boolean | no | Is this field required |
| `qualification_module_list.parentName` | String | no | Parent qualification information Key |
| `support` | Boolean | no | Does the current category require uploading qualification information |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.category.itemQualification.list?timestamp=1791051597715&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&category_id=200001426&local=zh_CN&channel_seller_id=2678881002&product_id=1005012386744324&custom_property=%7B%22seller_register_country%22%3A%22%5C%22CN%5C%22%22%2C%22region_saleable_condition%22%3A%7B%22DE%22%3Atrue%2C%22UK%22%3Atrue%7D%2C%22product_id%22%3A%221005012386744324%22%2C%22business_type%22%3A%22%5C%22fullyManaged%5C%22%22%2C%22first_publish_time%22%3A%221717020845123%22%2C%22channel_seller_id%22%3A%222678881002%22%2C%22title%22%3A%22%5C%22Do+not+Modify+the+Price-01+Test%5C%22%22%2C%22ship_to_country%22%3A%5B%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%2C%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%5D%2C%22properties%22%3A%7B%22277%22%3A%5B33%2C44%5D%2C%22366%22%3A%5B11%2C22%5D%7D%2C%22semi_hosted_country%22%3A%5B%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%2C%22%5B%5C%22DE%5C%22%2C%5C%22UK%5C%22%5D%22%5D%7D'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.category.itemQualification.list','GET')
request.add_api_param('category_id', '200001426')
request.add_api_param('local', 'zh_CN')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('product_id', '1005012386744324')
request.add_api_param('custom_property', '{\\"seller_register_country\\":\\"\\\\\\"CN\\\\\\"\\",\\"region_saleable_condition\\":{\\"DE\\":true,\\"UK\\":true},\\"product_id\\":\\"1005012386744324\\",\\"business_type\\":\\"\\\\\\"fullyManaged\\\\\\"\\",\\"first_publish_time\\":\\"1717020845123\\",\\"channel_seller_id\\":\\"2678881002\\",\\"title\\":\\"\\\\\\"Do not Modify the Price-01 Test\\\\\\"\\",\\"ship_to_country\\":[\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\",\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\"],\\"properties\\":{\\"277\\":[33,44],\\"366\\":[11,22]},\\"semi_hosted_country\\":[\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\",\\"[\\\\\\"DE\\\\\\",\\\\\\"UK\\\\\\"]\\"]}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "timeStamp": "data",
 "code": "0",
 "success": "true",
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
