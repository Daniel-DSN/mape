# Overseas managed stores-query individual product

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1635

## Overview

Overseas managed stores-query individual product 

- **Last modified**: 2024-06-25 13:52:17
- **Views**: 5094
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the fully managed store channel_seller_id with business_type = LOCAL_SERVICE |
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
| `local_service_product_dto` | Object | yes | Product Model |
| `local_service_product_dto.product_sku_list` | Object[] | yes | SKU information of the product |
| `local_service_product_dto.product_sku_list.supply_price` | String | yes | sku supply price |
| `local_service_product_dto.product_sku_list.sku_property_list` | Object[] | yes | Sku attribute object list, allowing 1-3 sku attribute objects, arranged in the order of sku attributes. The sku attribute is obtained from the category attribute interface getAttributesResultByCateId. This item value is entered as sku attribute, and ordinary category attributes cannot be entered. |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_value` | String | yes | SKU attribute value |
| `local_service_product_dto.product_sku_list.sku_property_list.image_url_list` | String[] | yes | Image that will represent the variation of the product. The url can point to a seller's server or to AliExpress photobank. In order to obtain more information about the photobank and how to upload images, please visit the following api: aliexpress.photobank.redefining.uploadimageforsdk |
| `local_service_product_dto.product_sku_list.sku_property_list.property_value_id` | Number | yes | SKU attribute value ID |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_name` | String | yes | SKU attribute name |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_id` | Number | yes | SKU attribute ID |
| `local_service_product_dto.product_sku_list.sku_property_list.property_value_definition_name` | String | yes | SKU attribute alias |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_image` | String | yes | SKU Image URL |
| `local_service_product_dto.product_sku_list.sku_property_list.plug_parent_property_id` | Number | no | 插头属性SKU级联属性父属性id |
| `local_service_product_dto.product_sku_list.sku_property_list.plug_parent_value_id` | Number | no | 插头属性SKU级联属性父属性值id |
| `local_service_product_dto.product_sku_list.id` | String | yes | SKU id field, format: "sku_property_id:property_value_id" |
| `local_service_product_dto.product_sku_list.sku_id` | Number | yes | skuId, a unique identifier generated internally by AE. |
| `local_service_product_dto.product_sku_list.sku_code` | String | yes | Sku merchant code. Format: half-width alphanumeric, length 20, no spaces, greater than and less than signs. If the user only fills in the retail price (productprice) and the product code, a complete SKU record needs to be generated and submitted, otherwise the product code cannot be saved. The system will think that only the retail price is submitted without the SKU, resulting in the product edit not being saved. |
| `local_service_product_dto.product_sku_list.status` | String | yes | The status of the sku, whether it is for sale, active: for sale; inactive: not for sale |
| `local_service_product_dto.product_sku_list.package_weight` | String | no | sku level weight, KG, please complete the required verification |
| `local_service_product_dto.product_sku_list.package_height` | String | no | sku level height. cm, please complete the required verification |
| `local_service_product_dto.product_sku_list.package_width` | String | no | sku level width. cm, please complete the required verification |
| `local_service_product_dto.product_sku_list.package_length` | String | no | sku level length. cm, please complete the required verification |
| `local_service_product_dto.product_sku_list.effective_supply_price` | String | no | sku current effective supply price |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list` | Object[] | no | sku is divided into destination country supply price, GLO represents other countries/regions |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_code` | String | no | Destination country code GLO, KR, etc. |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.money_value` | String | no | Supply price by destination country |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.current_effective_supply_price` | String | no | Current effective supply price by destination country |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_stock_ware_stype` | String | no | SKU categorized by country for warehousing and distribution |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_ware_saled` | Boolean | no | Are platform warehouses unsellable? |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_goods_value` | String | no | Value of goods supplied by the destination country |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_logistic_value` | String | no | Logistics costs for goods supplied from different countries |
| `local_service_product_dto.product_sku_list.sellable_quantity` | Number | no | Merchant warehouse inventory |
| `local_service_product_dto.product_sku_list.package_weight_unit` | String | no | American sku unit of weight |
| `local_service_product_dto.product_sku_list.sku_desc_property_list` | Object[] | no | SKU dimension attribute information（Only SKU packing related attribute can be used) |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_value` | String | no | SKU dimension attribute value |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.property_value_id` | Number | no | SKU dimension attribute value ID |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_name` | String | no | SKU dimension attribute name |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_id` | Number | no | SKU dimension attribute ID |
| `local_service_product_dto.product_sku_list.special_product_type_list` | String[] | no | Logistics attributes, special product types: Internal battery: 274526, Weak magnetic field: 274452 |
| `local_service_product_dto.product_sku_list.sku_stock_ware_type` | String | no | SKU dimension warehousing and distribution type |
| `local_service_product_dto.product_sku_list.glo_goods_value` | String | no | GLO's price including shipping corresponds to the value of the goods. |
| `local_service_product_dto.product_sku_list.glo_logistic_value` | String | no | GLO's price including shipping covers the corresponding logistics fees. |
| `local_service_product_dto.multimedia` | Object | yes | Product multimedia information |
| `local_service_product_dto.multimedia.video_list` | Object[] | yes | Multimedia information. |
| `local_service_product_dto.multimedia.video_list.poster_url` | String | yes | Video Cover |
| `local_service_product_dto.multimedia.video_list.media_type` | String | yes | Video type: MAIN_IMAGE_VIDEO |
| `local_service_product_dto.multimedia.video_list.media_id` | Number | yes | Media id, |
| `local_service_product_dto.multimedia.market_image_list` | Object[] | yes | Marketing diagram list |
| `local_service_product_dto.multimedia.market_image_list.image_type` | Number | yes | 1: represents a long image, the size is 750*1000; 2: represents a square image, the size is 800*800 |
| `local_service_product_dto.multimedia.market_image_list.url` | String | yes | Marketing Image URL |
| `local_service_product_dto.multimedia.main_image_list` | String[] | yes | Product main image list |
| `local_service_product_dto.multimedia.customized_images` | Object | no | customizedImages |
| `local_service_product_dto.package_dto` | Object | yes | Package Information |
| `local_service_product_dto.package_dto.lot_num` | Number | yes | Quantity per Pack |
| `local_service_product_dto.package_dto.product_unit` | Number | yes | Product Unit |
| `local_service_product_dto.package_dto.package_type` | Boolean | yes | Package sales: true Non-package sales: false |
| `local_service_product_dto.product_ext_dto` | Object | yes | Extended Information |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list` | Object[] | yes | Qualification Information |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.type` | String | yes | Qualification information type: "image", "text" |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.value` | String | yes | Specific qualification information: image link or text |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.key` | String | yes | Qualification information key, the key under each category is different, please call the qualification information query interface first: aliexpress.category.qualifications.list, query the corresponding key and type |
| `local_service_product_dto.product_ext_dto.msr_eu_id` | Number | yes | EU responsible person ID, you need to call the query EU responsible person list interface: aliexpress.category.eu.responsible.persons.list, to get the corresponding EU responsible person list |
| `local_service_product_dto.product_ext_dto.size_chart_id` | String | yes | The size template ID associated with the product |
| `local_service_product_dto.product_ext_dto.size_chart_id_list` | Number[] | no | List of size template IDs associated with the product |
| `local_service_product_dto.product_ext_dto.extParam` | String | no | JSON format extended parameter new_standard_size_chart whether it is a new size product |
| `local_service_product_dto.product_ext_dto.delivery_time` | Number | no | Delivery period |
| `local_service_product_dto.product_ext_dto.manufacturer_id` | Number | no | manufacturer id |
| `local_service_product_dto.product_ext_dto.product_manual` | String | no | productManual |
| `local_service_product_dto.product_ext_dto.influencer_video_info` | Object | no | influencer video info |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video` | Object | no | default influencer video |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video.media_id` | Number | no | Video ID |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video.poster_url` | String | no | Poster image URL |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos` | Object[] | no | national influencer video |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.media_id` | Number | no | Video ID |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.poster_url` | String | no | Poster image URL |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.country` | String | no | country |
| `local_service_product_dto.product_info_dto` | Object | yes | Basic information of the product |
| `local_service_product_dto.product_info_dto.subject_list` | Object[] | yes | Product multilingual title |
| `local_service_product_dto.product_info_dto.subject_list.locale` | String | yes | Language: en_US |
| `local_service_product_dto.product_info_dto.subject_list.value` | String | yes | Multilingual title content |
| `local_service_product_dto.product_info_dto.gmt_modified` | String | yes | Modified Date |
| `local_service_product_dto.product_info_dto.product_id` | Number | yes | Product ID |
| `local_service_product_dto.product_info_dto.gmt_create` | String | yes | Create time |
| `local_service_product_dto.product_info_dto.locale` | String | yes | Original language: en_US |
| `local_service_product_dto.product_info_dto.currency_code` | String | yes | Currency unit. If this value is not provided, it will default to "USD"; non-Russian sellers do not need to provide this attribute value. For Russian overseas sellers, this unit value must be provided, such as: "RUB". |
| `local_service_product_dto.product_info_dto.category_id` | Number | yes | Category ID |
| `local_service_product_dto.product_info_dto.product_status_type` | String | no | Product status, including onSelling (on sale), PENDING_LAUNCH (pending launch), offline (offline), auditing (under review), editingRequired (failed review) |
| `local_service_product_dto.product_info_dto.postage_id` | Number | no | Shipping template id |
| `local_service_product_dto.product_info_dto.support_country_supply_price` | Boolean | no | Whether to set the supply price by country. If true, it means that the sku needs to take the country supply price of dest_country_supply_price_list. If false, it directly takes supply_price |
| `local_service_product_dto.product_property_list` | Object[] | yes | Product attribute list |
| `local_service_product_dto.product_property_list.attr_value_start` | String | yes | Attribute value interval starts |
| `local_service_product_dto.product_property_list.attr_value_id` | Number | yes | Attribute value id |
| `local_service_product_dto.product_property_list.attr_value_end` | String | yes | End of attribute value interval |
| `local_service_product_dto.product_property_list.attr_value` | String | yes | Attribute Value Name |
| `local_service_product_dto.product_property_list.attr_value_unit` | String | yes | Attribute Unit |
| `local_service_product_dto.product_property_list.attr_name` | String | yes | Property Name |
| `local_service_product_dto.product_property_list.attr_name_id` | Number | yes | Attribute id |
| `local_service_product_dto.detail_source_list` | Object[] | yes | Detailed description list |
| `local_service_product_dto.detail_source_list.mobile_detail` | String | yes | For detailed description of the mobile terminal, please refer to the specific format: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_service_product_dto.detail_source_list.locale` | String | yes | Detailed language: en_US |
| `local_service_product_dto.detail_source_list.web_detail` | String | yes | PC-side detailed description content, please note!!! For the verification rules of PC-side detailed description content: the number of related modules (relation) is at most 1, and the total number of information modules under PC-side detailed description is at most 3. When type="html" and its content contains related modules (relation) or custom modules (custom), the related modules and custom modules will also be counted. Please check whether there are related modules (relation) and custom modules (custom) in the "html" module. Please do a pre-check to avoid repeated counting. For the specific format, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_service_product_dto.plan_id` | String | no | plan id |
| `success` | Boolean | yes | Request result: success, failure |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051565848' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'product_id=1005005246838039' \\
-d 'channel=AE_GLOBAL' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.query')
request.add_api_param('channel_seller_id', '2678881002')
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
 "local_service_product_dto": {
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
 "customized_images": {},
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
 "sku_desc_property_list": [
 {
 "sku_property_value": "Bottle",
 "sku_property_name": "Pack unit",
 "property_value_id": "3525584",
 "sku_property_id": "400074401"
 }
 ],
 "package_weight_unit": "1",
 "effective_supply_price": "54.00",
 "sku_id": "12000031591659476",
 "supply_price": "66.00",
 "package_width": "1.00",
 "sku_property_list": [
 {
 "sku_property_value": "Yellow",
 "sku_image": "https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg",
 "plug_parent_value_id": "332311",
 "sku_property_name": "Color",
 "plug_parent_property_id": "33",
 "property_value_definition_name": "123",
 "image_url_list": [],
 "property_value_id": "366",
 "sku_property_id": "14"
 }
 ],
 "package_height": "1.00",
 "sku_stock_ware_type": "sw",
 "package_length": "1.00",
 "dest_country_supply_price_list": [
 {
 "country_code": "GLO",
 "country_logistic_value": "23.12",
 "money_value": "12.32",
 "country_ware_saled": "true",
 "country_stock_ware_stype": "sw",
 "country_goods_value": "12.31",
 "current_effective_supply_price": "23.32"
 }
 ],
 "sellable_quantity": "200",
 "package_weight": "1.00",
 "id": "14:366",
 "glo_goods_value": "12.1",
 "glo_logistic_value": "13.2",
 "sku_code": "ssss",
 "special_product_type_list": [
 274526,
 274452
 ],
 "status": "active"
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
 "support_country_supply_price": "false",
 "product_status_type": "onSelling",
 "gmt_modified": "2023-01-03 00:27:54",
 "locale": "en_US",
 "currency_code": "CNY"
 },
 "package_dto": {
 "lot_num": "1",
 "package_type": "false",
 "product_unit": "100000015"
 },
 "detail_source_list": [
 {
 "mobile_detail": "{\\"version\\":\\"2.0.0\\",\\"moduleList\\":[{\\"type\\":\\"text\\",\\"texts\\":[{\\"content\\":\\"234\\",\\"class\\":\\"body\\"}]},{\\"type\\":\\"text\\",\\"texts\\":[{\\"content\\":\\"23211\\",\\"class\\":\\"body\\"}]}]}",
 "locale": "en_US",
 "web_detail": "{\\"version\\":\\"2.0.0\\",\\"moduleList\\":[{\\"type\\":\\"html\\",\\"html\\":{\\"content\\":\\"\&lt;p\&gt;234\&lt;/p\&gt;\&lt;p\&gt;23211\&lt;/p\&gt;\\"}}]}"
 }
 ],
 "product_ext_dto": {
 "manufacturer_id": "20",
 "msr_eu_id": "270",
 "aeop_qualification_struct_list": [
 {
 "type": "image",
 "value": "https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg",
 "key": "US_FCC_Certificate"
 }
 ],
 "extParam": "\\"{\\\\\\"new_standard_size_chart\\\\\\":\\\\\\"1\\\\\\"}\\"",
 "size_chart_id": "null",
 "delivery_time": "7",
 "influencer_video_info": {
 "influencer_video": {
 "media_id": "123456",
 "poster_url": "http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg"
 },
 "national_influencer_videos": [
 {
 "country": "ES",
 "media_id": "123456",
 "poster_url": "http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg"
 }
 ]
 },
 "product_manual": "productManual",
 "size_chart_id_list": [
 123,
 456
 ]
 },
 "plan_id": "123213"
 },
 "success": "true",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `000003` | 商品不存在或请求参数校验失败 | 1. Verify that the productId is correct and the product exists under your seller account. 2. Check that all required request parameters (e.g., channelSellerId, productId) are provided and valid. |
| `160003` | Field {0} is locked and cannot be edited | Locked fields cannot be edited; verify the information based on the dynamically returned components and do not modify it. |
