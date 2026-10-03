# aliexpress local crossborder product detail query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1740

## Overview

local crossborder product detail query

- **Last modified**: 2024-11-19 20:36:44
- **Views**: 1929
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.product.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the overseas hosted store channel_seller_id with business_type = AE_GLOBAL |
| `product_id` | Number | yes | Product ID |
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |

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
| `success` | Boolean | yes | Request result: success, failure |
| `local_cb_product_dto` | Object | yes | Product Model |
| `local_cb_product_dto.product_property_list` | Object[] | yes | Product attribute list |
| `local_cb_product_dto.product_property_list.attr_value_start` | String | yes | Attribute value interval starts |
| `local_cb_product_dto.product_property_list.attr_value_id` | Number | yes | Attribute value id |
| `local_cb_product_dto.product_property_list.attr_value_end` | String | yes | Attribute value interval ends |
| `local_cb_product_dto.product_property_list.attr_value` | String | yes | Attribute Value Name |
| `local_cb_product_dto.product_property_list.attr_value_unit` | String | yes | Attribute Unit |
| `local_cb_product_dto.product_property_list.attr_name` | String | yes | Property Name |
| `local_cb_product_dto.product_property_list.attr_name_id` | Number | yes | property id |
| `local_cb_product_dto.detail_source_list` | Object[] | yes | Detailed description list |
| `local_cb_product_dto.detail_source_list.is_auto_translate` | Boolean | yes | is auto translated detail info |
| `local_cb_product_dto.detail_source_list.mobile_detail` | String | yes | For detailed description of the mobile terminal, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_cb_product_dto.detail_source_list.locale` | String | yes | Detailed language: en_US |
| `local_cb_product_dto.detail_source_list.web_detail` | String | yes | PC-side detailed description content, please note!!! For the verification rules of PC-side detailed description content: the number of related modules (relation) is at most 1, and the total number of information modules under PC-side detailed description is at most 3. When type="html" and its content contains related modules (relation) or custom modules (custom), the related modules and custom modules will also be counted. Please check whether there are related modules (relation) and custom modules (custom) in the "html" module. Please do a pre-check to avoid repeated counting. For the specific format, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_cb_product_dto.multimedia` | Object | yes | Product multimedia information |
| `local_cb_product_dto.multimedia.video_list` | Object[] | yes | Multimedia information. |
| `local_cb_product_dto.multimedia.video_list.poster_url` | String | yes | Video Cover |
| `local_cb_product_dto.multimedia.video_list.media_type` | String | yes | Video type: MAIN_IMAGE_VIDEO |
| `local_cb_product_dto.multimedia.video_list.media_id` | Number | yes | Media id, |
| `local_cb_product_dto.multimedia.market_image_list` | Object[] | yes |  |
| `local_cb_product_dto.multimedia.market_image_list.image_type` | Number | yes | 1: represents a long image, the size is 750*1000; 2: represents a square image, the size is 800*800 |
| `local_cb_product_dto.multimedia.market_image_list.url` | String | yes | Marketing Image URL |
| `local_cb_product_dto.multimedia.main_image_list` | String[] | yes | Product main image list |
| `local_cb_product_dto.product_sku_list` | Object[] | yes | SKU information of the product |
| `local_cb_product_dto.product_sku_list.ipm_sku_stock` | Number | yes | inventory |
| `local_cb_product_dto.product_sku_list.shipto_country` | String | yes | ISO country code |
| `local_cb_product_dto.product_sku_list.discount_price` | String | yes | daily sale price of shipto_country |
| `local_cb_product_dto.product_sku_list.ext_param` | String | yes | extra param json |
| `local_cb_product_dto.product_sku_list.sku_price` | String | yes | sku price. range 0.01-100000  |
| `local_cb_product_dto.product_sku_list.sku_stock` | Boolean | yes | ture if at least one sku has stock |
| `local_cb_product_dto.product_sku_list.sku_discount_price` | String | yes | sku discount price |
| `local_cb_product_dto.product_sku_list.ean_code` | String | yes | eancode |
| `local_cb_product_dto.product_sku_list.sku_property_list` | Object[] | yes | Sku attribute object list, allowing 1-3 sku attribute objects, arranged in the order of sku attributes. The sku attribute is obtained from the category attribute interface getAttributesResultByCateId. This item value is entered as sku attribute, and ordinary category attributes cannot be entered. |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_value` | String | yes | SKU attribute value |
| `local_cb_product_dto.product_sku_list.sku_property_list.image_url_list` | String[] | yes | Women's clothing category sku set, 3:4 pictures, picture quantity limit: 3 to 6 pictures. Parameters required for leaf categories under Women's clothing (200000345) |
| `local_cb_product_dto.product_sku_list.sku_property_list.property_value_id` | Number | yes | SKU attribute value ID |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_name` | String | yes | SKU attribute name |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_id` | Number | yes | SKU attribute ID |
| `local_cb_product_dto.product_sku_list.sku_property_list.property_value_definition_name` | String | yes | SKU attribute alias |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_image` | String | yes | SKU Image URL |
| `local_cb_product_dto.product_sku_list.sku_bulk_order` | Number | yes | min sku num to participate wholesale |
| `local_cb_product_dto.product_sku_list.id` | String | yes | SKU id field, format: "sku_property_id:property_value_id" |
| `local_cb_product_dto.product_sku_list.s_kuavailable_stock` | Number | yes | sku available stock  |
| `local_cb_product_dto.product_sku_list.currency_code` | String | yes | currency e.g. USD |
| `local_cb_product_dto.product_sku_list.barcode` | String | yes | barcode |
| `local_cb_product_dto.product_sku_list.sku_id` | Number | yes | sku id generated by AE |
| `local_cb_product_dto.product_sku_list.sku_code` | String | yes | sku code set by seller |
| `local_cb_product_dto.package_dto` | Object | yes | Package Information |
| `local_cb_product_dto.package_dto.base_unit` | Number | yes | freight fee won't increase below this value range:[1-1000] |
| `local_cb_product_dto.package_dto.add_weight` | String | yes | freight weight increase %thisValue per add_unit num.Range:[0.001-500.000](KG) ,Keep three decimal places and use a carry system  |
| `local_cb_product_dto.package_dto.package_height` | String | yes | product height |
| `local_cb_product_dto.package_dto.gross_weight` | String | yes | product weight |
| `local_cb_product_dto.package_dto.is_pack_sell` | Boolean | yes | is customized weight calculate |
| `local_cb_product_dto.package_dto.lot_num` | Number | yes | Quantity per Pack |
| `local_cb_product_dto.package_dto.package_width` | String | yes | product width |
| `local_cb_product_dto.package_dto.package_length` | String | yes | product length |
| `local_cb_product_dto.package_dto.product_unit` | Number | yes | Product Unit |
| `local_cb_product_dto.package_dto.package_type` | Boolean | yes | Package sales: true Non-package sales: false |
| `local_cb_product_dto.package_dto.add_unit` | Number | yes | freight fee increase per %thisValue num. Range:[1-1000] |
| `local_cb_product_dto.product_info_dto` | Object | yes | Basic information of the product |
| `local_cb_product_dto.product_info_dto.subject_list` | Object[] | yes | Product multilingual title |
| `local_cb_product_dto.product_info_dto.subject_list.locale` | String | yes | Language: en_US |
| `local_cb_product_dto.product_info_dto.subject_list.value` | String | yes | Multilingual title content |
| `local_cb_product_dto.product_info_dto.gmt_modified` | String | yes | modify time |
| `local_cb_product_dto.product_info_dto.postage_id` | Number | yes | Shipping strategy id. |
| `local_cb_product_dto.product_info_dto.product_id` | Number | yes | Product ID |
| `local_cb_product_dto.product_info_dto.product_status_type` | String | yes | Product status, including onSelling (on sale), PENDING_LAUNCH (pending launch), offline (offline), auditing (under review), editingRequired (failed review) |
| `local_cb_product_dto.product_info_dto.locale` | String | yes | Original language: e.g. en_US, ko_KR |
| `local_cb_product_dto.product_info_dto.gmt_create` | String | yes | Create time |
| `local_cb_product_dto.product_info_dto.currency_code` | String | yes | Currency unit. If this value is not provided, it will default to "USD"; non-Russian sellers do not need to provide this attribute value. For Russian overseas sellers, this unit value must be provided, such as: "RUB". |
| `local_cb_product_dto.product_info_dto.category_id` | Number | yes | Category ID |
| `local_cb_product_dto.product_ext_dto` | Object | yes | Extended Information |
| `local_cb_product_dto.product_ext_dto.manufacturer_id` | Number | yes | manufacturer id |
| `local_cb_product_dto.product_ext_dto.size_chart_id_list` | Number[] | yes | List of size template IDs associated with the product |
| `local_cb_product_dto.product_ext_dto.reduce_strategy` | String | yes | reduce strategy of stock |
| `local_cb_product_dto.product_ext_dto.size_chart_id` | Number | yes | size chart id |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list` | Object[] | yes | Qualification Information |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.type` | String | yes | Qualification information type: "image", "text" |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.value` | String | yes | Specific qualification information: image link or text |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.key` | String | yes | Qualification information key, the key under each category is different, please call the qualification information query interface first: aliexpress.category.qualifications.list, query the corresponding key and type |
| `local_cb_product_dto.product_ext_dto.msr_eu_id` | Number | yes | EU responsible person ID, you need to call the query EU responsible person list interface: aliexpress.category.eu.responsible.persons.list, to get the corresponding EU responsible person list |
| `local_cb_product_dto.product_ext_dto.bulk_info` | Object | yes | Wholesale price info |
| `local_cb_product_dto.product_ext_dto.bulk_info.bulk_discount` | Number | yes | min wholesale num. [2~100000], bulk_order&bulk_discount should be both nonnull or both empty |
| `local_cb_product_dto.product_ext_dto.bulk_info.bulk_order` | Number | yes | wholesale discount percentage. integer required . [1~99], bulk_order&bulk_discount should be both nonnull or both empty |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration` | Object | yes | price configuation by nation. null will not change anything, empty object will delete this configuration. |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration.configuration_data` | String | yes | price configuation type: percentage：modify price by percentage(negative rate supported but >= -50); relative : modify price by add a delta price(negative supported); absolute：modify value to this fixed price |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration.configuration_type` | String | yes | price rule configuration of json format. 1) based on percentage [{"shiptoCountry":"US","percentage":"5"},{"shiptoCountry":"RU","percentage":"-2"}] shiptoCountry for ISO national code, percentage for a additional rato based on sku_price(negative number for a price decrease; 2) based on absolute value [{"absoluteQuoteMap":{"14:173":"1.0"},"shiptoCountry":"RU"},{"absoluteQuoteMap":{"14:173":"2.0"},"shiptoCountry":"US"}] absoluteQuoteMap for the (product_sku_list->id:price) setting; |
| `local_cb_product_dto.product_ext_dto.delivery_time` | Number | yes | delivery time |
| `local_cb_product_dto.product_ext_dto.ext_param` | String | yes | extra param |
| `local_cb_product_dto.product_ext_dto.group_id` | Number | yes | group id of product |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.product.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051569790' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=6046768601' \\
-d 'product_id=1005005246838039' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.product.query')
request.add_api_param('channel_seller_id', '6046768601')
request.add_api_param('product_id', '1005005246838039')
request.add_api_param('channel', 'AE_GLOBAL')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "local_cb_product_dto": {
 "product_property_list": [
 {
 "attr_name_id": "2",
 "attr_value_id": "201512802",
 "attr_value_unit": "null",
 "attr_name": "Brand Name",
 "attr_value_start": "null",
 "attr_value_end": "null",
 "attr_value": "None"
 }
 ],
 "multimedia": {
 "market_image_list": [
 {
 "url": "https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg",
 "image_type": "2"
 }
 ],
 "main_image_list": [],
 "video_list": [
 {
 "media_type": "MAIN_IMAGE_VIDEO",
 "poster_url": "https://ae01.alicdn.com/kf/S8e8c5e22306a4779a4acdc616e073432N.jpg",
 "media_id": "1100114296333"
 }
 ]
 },
 "product_sku_list": [
 {
 "sku_discount_price": "10.01",
 "discount_price": "9.98",
 "ipm_sku_stock": "33",
 "sku_stock": "true",
 "sku_id": "120023123123",
 "ean_code": "234AFEA3",
 "currency_code": "USD",
 "shipto_country": "FR",
 "sku_property_list": [
 {
 "sku_property_value": "Yellow",
 "sku_image": "https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg",
 "sku_property_name": "Color",
 "property_value_definition_name": "123",
 "property_value_id": "366",
 "sku_property_id": "14"
 }
 ],
 "sku_price": "200.07",
 "ext_param": "\\"{\\\\\\"isSkuVatPrice\\\\\\":true}\\"",
 "id": "14:366",
 "sku_bulk_order": "10",
 "barcode": "0",
 "sku_code": "cfas00978",
 "s_kuavailable_stock": "33"
 }
 ],
 "product_info_dto": {
 "gmt_create": "2023-01-02 23:47:08",
 "postage_id": "122322",
 "subject_list": [
 {
 "locale": "en_US",
 "value": "test 1226-10"
 }
 ],
 "category_id": "623",
 "product_id": "1005005099159662",
 "product_status_type": "onSelling",
 "gmt_modified": "2023-01-02 23:47:08",
 "locale": "en_US",
 "currency_code": "CNY"
 },
 "package_dto": {
 "package_width": "12",
 "lot_num": "3",
 "add_weight": "11.11",
 "package_height": "23",
 "add_unit": "10",
 "package_length": "22",
 "gross_weight": "2.3",
 "package_type": "false",
 "product_unit": "100000015",
 "base_unit": "2",
 "is_pack_sell": "false"
 },
 "detail_source_list": [
 {
 "mobile_detail": "{\\"version\\":\\"2.0.0\\",\\"moduleList\\":[{\\"type\\":\\"text\\",\\"texts\\":[{\\"content\\":\\"234\\",\\"class\\":\\"body\\"}]},{\\"type\\":\\"text\\",\\"texts\\":[{\\"content\\":\\"23211\\",\\"class\\":\\"body\\"}]}]}",
 "is_auto_translate": "false",
 "locale": "en_US",
 "web_detail": "product detail desc"
 }
 ],
 "product_ext_dto": {
 "manufacturer_id": "20",
 "msr_eu_id": "270",
 "bulk_info": {
 "bulk_discount": "5",
 "bulk_order": "80"
 },
 "aeop_qualification_struct_list": [
 {
 "type": "image",
 "value": "https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg",
 "key": "US_FCC_Certificate"
 }
 ],
 "group_id": "333",
 "reduce_strategy": "place_order_withhold或payment_success_deduct",
 "size_chart_id": "123",
 "aeop_national_quote_configuration": {
 "configuration_data": "absolute",
 "configuration_type": "[{\\"shiptoCountry\\":\\"US\\",\\"percentage\\":\\"5\\"},{\\"shiptoCountry\\":\\"RU\\",\\"percentage\\":\\"-2\\"}]"
 },
 "delivery_time": "7",
 "ext_param": "\\"{\\\\\\"isSkuVatPrice\\\\\\":true}\\"",
 "size_chart_id_list": [
 123,
 456
 ]
 }
 },
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `100043` | 传入的 product_id 在平台查询不到对应商品，商品不存在、已删除或不属于当前授权账号的本地跨境商品。 | 1. Verify that the product_id belongs to the authorized account (channel_seller_id) and is still valid. Do not reuse cached or stale IDs from other business lines - first call the product list/search API to obtain up-to-date product IDs, then query the details. 2. Make sure the product has not been deleted and is a Local Cross-Border (Local CB) product; remove any deleted or non-owned product IDs from your request batch and retry. |
