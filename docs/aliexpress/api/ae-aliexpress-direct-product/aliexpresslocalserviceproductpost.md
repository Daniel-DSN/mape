# Overseas managed store-product release

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1633

## Overview

Overseas managed store-product release

- **Last modified**: 2024-06-25 13:52:16
- **Views**: 6906
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.post`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the overseas hosted store channel_seller_id with business_type = LOCAL_SERVCICE |
| `local_service_product_dto` | Object | yes | Product Model |
| `local_service_product_dto.package_dto` | Object | yes | Package Information |
| `local_service_product_dto.package_dto.lot_num` | Number | no | Quantity per Pack |
| `local_service_product_dto.package_dto.product_unit` | Number | no | Product Unit.  100000000: (bag/bags) 100000001: (barrel/barrels) 100000002: (bushel/bushels) 100078580: (carton) 100078581: (centimeter) 100000003: (cubic meter) 100000004: (dozen) 100078584: (feet) 100000005: (gallon) 100000006: (gram) 100078587: (inch) 100000007: (kilogram) 100078589: (kiloliter) 100000008: (kilometer) 100078559: (liter/liters) 100000009: (long ton) 100000010: (meter) 100000011: (metric ton) 100078560: (milligram) 100078596: (milliliter) 100078597: (millimeter) 100000012: (ounce) 100000014: (pack/packs) 100000013: (pair) 100000015: (piece/pieces) 100000016: (pound) 100078603: (quart) 100000017: (set/sets) 100000018: (short ton) 100078606: (square feet) 100078607: (square inch) 100000019: (square meter) 100078609: (square yard) 100000020: (ton) 100078558: (yard/yards) |
| `local_service_product_dto.package_dto.package_type` | Boolean | no | Package sales: true Non-package sales: false |
| `local_service_product_dto.product_info_dto` | Object | yes | Basic information of the product |
| `local_service_product_dto.product_info_dto.subject_list` | Object[] | yes | Product title |
| `local_service_product_dto.product_info_dto.subject_list.locale` | String | yes | Language: en_US |
| `local_service_product_dto.product_info_dto.subject_list.value` | String | yes | Multilingual title content |
| `local_service_product_dto.product_info_dto.locale` | String | yes | Product original language: en_US |
| `local_service_product_dto.product_info_dto.currency_code` | String | no | Currency unit. If this value is not provided, it will default to "USD"; non-Russian sellers do not need to provide this attribute value. For Russian overseas sellers, this unit value must be provided, such as: "RUB". |
| `local_service_product_dto.product_info_dto.category_id` | Number | yes | Category ID |
| `local_service_product_dto.product_info_dto.postage_id` | Number | yes | Shipping template id |
| `local_service_product_dto.product_info_dto.support_country_supply_price` | Boolean | no | Whether to support the setting of the supply price by destination country. The default value is false. If you need to set the supply price by destination country, pass true, and the dest_country_supply_price_list of the sku dimension will be used to obtain the supply price of the destination country. |
| `local_service_product_dto.product_ext_dto` | Object | yes | Extended Information |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list` | Object[] | no | Qualification Information |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.type` | String | no | Qualification information type: "image", "text" |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.value` | String | no | Specific qualification information: image link or text |
| `local_service_product_dto.product_ext_dto.aeop_qualification_struct_list.key` | String | no | Qualification information key, the key under each category is different, please call the qualification information query interface first: aliexpress.category.qualifications.list, query the corresponding key and type |
| `local_service_product_dto.product_ext_dto.msr_eu_id` | Number | no | EU responsible person ID, you need to call the query EU responsible person list interface: aliexpress.category.eu.responsible.persons.list, to get the corresponding EU responsible person list |
| `local_service_product_dto.product_ext_dto.size_chart_id` | Number | no | The size template ID associated with the product |
| `local_service_product_dto.product_ext_dto.size_chart_id_list` | Number[] | no | List of size template IDs associated with the product |
| `local_service_product_dto.product_ext_dto.delivery_time` | Number | no | Delivery period, the delivery time promised by the merchant |
| `local_service_product_dto.product_ext_dto.manufacturer_id` | Number | no | manufacturer id |
| `local_service_product_dto.product_ext_dto.ext_param` | String | no | Extended Field Parameters |
| `local_service_product_dto.product_ext_dto.product_manual` | String | no | product_manual |
| `local_service_product_dto.product_ext_dto.influencer_video_info` | Object | no | influencer video info |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video` | Object | no | default influencer video |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video.media_id` | Number | no | Video ID |
| `local_service_product_dto.product_ext_dto.influencer_video_info.influencer_video.poster_url` | String | no | Poster image URL |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos` | Object[] | no | national influencer video |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.media_id` | Number | no | Video ID |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.poster_url` | String | no | Poster image URL |
| `local_service_product_dto.product_ext_dto.influencer_video_info.national_influencer_videos.country` | String | no | country |
| `local_service_product_dto.product_property_list` | Object[] | yes | Product attribute list. see aliexpress.category.redefining.getchildattributesresultbypostcateidandpath |
| `local_service_product_dto.product_property_list.attr_value_start` | String | no | Attribute value interval starts |
| `local_service_product_dto.product_property_list.attr_value_id` | Number | no | Attribute value id.  see aliexpress.category.redefining.getchildattributesresultbypostcateidandpath |
| `local_service_product_dto.product_property_list.attr_value_end` | String | no | Attribute value interval ends |
| `local_service_product_dto.product_property_list.attr_value` | String | no | Attribute Value Name |
| `local_service_product_dto.product_property_list.attr_value_unit` | String | no | Attribute Unit |
| `local_service_product_dto.product_property_list.attr_name` | String | no | Property Name |
| `local_service_product_dto.product_property_list.attr_name_id` | Number | no | Attribute id.  see aliexpress.category.redefining.getchildattributesresultbypostcateidandpath |
| `local_service_product_dto.detail_source_list` | Object[] | yes | Detailed description list |
| `local_service_product_dto.detail_source_list.mobile_detail` | String | no | For detailed description of the mobile terminal, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_service_product_dto.detail_source_list.locale` | String | yes | Detailed language: en_US |
| `local_service_product_dto.detail_source_list.web_detail` | String | yes | PC-side detailed description content, please note!!! For the verification rules of PC-side detailed description content: the number of related modules (relation) is at most 1, and the total number of information modules under PC-side detailed description is at most 3. When type="html" and its content contains related modules (relation) or custom modules (custom), the related modules and custom modules will also be counted. Please check whether there are related modules (relation) and custom modules (custom) in the "html" module. Please do a pre-check to avoid repeated counting. For the specific format, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_service_product_dto.plan_id` | String | no | plan id |
| `local_service_product_dto.multimedia` | Object | yes | Media Information |
| `local_service_product_dto.multimedia.video_list` | Object[] | no | Video Information |
| `local_service_product_dto.multimedia.video_list.poster_url` | String | no | Video Cover |
| `local_service_product_dto.multimedia.video_list.media_type` | String | no | Video type: MAIN_IMAGE_VIDEO |
| `local_service_product_dto.multimedia.video_list.media_id` | Number | no | Media ID, obtained through the media center interface |
| `local_service_product_dto.multimedia.market_image_list` | Object[] | yes | Marketing diagram list. image_type 1&2 both required. |
| `local_service_product_dto.multimedia.market_image_list.image_type` | Number | yes | 1: represents a long image, the size is 750*1000; 2: represents a square image, the size is 800*800 |
| `local_service_product_dto.multimedia.market_image_list.url` | String | yes | Marketing Image URL |
| `local_service_product_dto.multimedia.main_image_list` | String[] | yes | Product main image list |
| `local_service_product_dto.multimedia.process_customized_images` | String | no | processCustomizedImages |
| `local_service_product_dto.multimedia.customized_images` | Object | no | customizedImages |
| `local_service_product_dto.product_sku_list` | Object[] | yes | sku list |
| `local_service_product_dto.product_sku_list.sku_code` | String | no | Sku Code |
| `local_service_product_dto.product_sku_list.status` | String | no | The status of the sku, whether it is for sale, active: for sale; inactive: not for sale |
| `local_service_product_dto.product_sku_list.package_weight` | String | yes | sku level weight, KG, please complete the required verification, up to two decimal places.For U.S. AliExpress direct sellers, the unit can be either pounds or ounces, where pounds can have a maximum of two decimal places and ounces must be a whole number. |
| `local_service_product_dto.product_sku_list.package_height` | String | yes | sku level height. cm, please complete the required verification.For U.S. AliExpress direct sellers, the unit is in inches. |
| `local_service_product_dto.product_sku_list.package_width` | String | yes | sku level width. cm, please complete the required verification.For U.S. AliExpress direct sellers, the unit is in inches. |
| `local_service_product_dto.product_sku_list.package_length` | String | yes | sku level length. cm, please complete the required verification.For U.S. AliExpress direct sellers, the unit is in inches. |
| `local_service_product_dto.product_sku_list.sellable_quantity` | Number | yes | Available inventory |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list` | Object[] | no | The supply price by destination country is optional. If you need to set the supply price for different destination countries, you can pass it through this field. For example, if the supply price for Spain is [{"ES":"23.43"}] |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_code` | String | yes | Country code, for example Spain: ES |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.money_value` | String | yes | Supply price corresponding to the destination country |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_goods_value` | String | no | Corresponding destination country supply price and value |
| `local_service_product_dto.product_sku_list.dest_country_supply_price_list.country_logistic_value` | String | no | Logistics costs corresponding to the supply price in the destination country |
| `local_service_product_dto.product_sku_list.package_weight_unit` | String | no | The weight unit for SKU in the United States (applicable only to U.S. sellers) is as follows: 1 represents pounds and 2 represents ounces.  |
| `local_service_product_dto.product_sku_list.sku_desc_property_list` | Object[] | no | SKU dimension attribute information（Only SKU packing related attribute can be used) |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_value` | String | no | SKU dimension attribute value |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.property_value_id` | Number | no | SKU dimension attribute value ID |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_name` | String | no | SKU dimension attribute name |
| `local_service_product_dto.product_sku_list.sku_desc_property_list.sku_property_id` | Number | no | SKU dimension attribute ID |
| `local_service_product_dto.product_sku_list.special_product_type_list` | String[] | no | Logistics attributes, special product types: Internal battery: 274526, Weak magnetic field: 274452 |
| `local_service_product_dto.product_sku_list.glo_goods_value` | String | no | The value of goods supplied by glo dimension including postage |
| `local_service_product_dto.product_sku_list.glo_logistic_value` | String | no | GLO Dimension Supply Price Logistics Fee |
| `local_service_product_dto.product_sku_list.supply_price` | String | yes | sku supply price |
| `local_service_product_dto.product_sku_list.sku_property_list` | Object[] | no | Sku attribute object list, allowing 1-3 sku attribute objects, arranged in the order of sku attributes. The sku attribute is obtained from the category attribute interface getAttributesResultByCateId. This item value is entered as sku attribute, and ordinary category attributes cannot be entered.  properties can be queried by this api: aliexpress.solution.sku.attribute.query |
| `local_service_product_dto.product_sku_list.sku_property_list.plug_parent_property_id` | Number | no | 插头属性SKU级联属性父属性id |
| `local_service_product_dto.product_sku_list.sku_property_list.plug_parent_value_id` | Number | no | 插头属性SKU级联属性父属性值id |
| `local_service_product_dto.product_sku_list.sku_property_list.image_url_list` | String[] | no | Image that will represent the variation of the product. The url can point to a seller's server or to AliExpress photobank. In order to obtain more information about the photobank and how to upload images, please visit the following api: aliexpress.photobank.redefining.uploadimageforsdk |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_value` | String | no | Sales attribute value |
| `local_service_product_dto.product_sku_list.sku_property_list.property_value_id` | Number | no | Sales attribute value id. properties can be queried by this api: aliexpress.solution.sku.attribute.query |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_name` | String | no | Sales attribute name |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_property_id` | Number | no | Sales attribute id. properties can be queried by this api: aliexpress.solution.sku.attribute.query |
| `local_service_product_dto.product_sku_list.sku_property_list.property_value_definition_name` | String | no | Sales attribute alias |
| `local_service_product_dto.product_sku_list.sku_property_list.sku_image` | String | no | sku picture |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click <a target='_blank' href='https://developers.aliexpress.com/doc.htm?docId=107468&docType=1'>here</a> for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | yes | Success, return product ID |
| `success` | Boolean | yes | Return result: success, failure |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.post' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051564454' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'channel=AE_GLOBAL' \
-d 'channel_seller_id=2678881002' \
-d 'local_service_product_dto=%7B%22product_property_list%22%3A%5B%7B%22attr_name_id%22%3A%222%22%2C%22attr_value_id%22%3A%22201512802%22%2C%22attr_value_unit%22%3A%22null%22%2C%22attr_name%22%3A%22Brand+Name%22%2C%22attr_value_start%22%3A%22null%22%2C%22attr_value_end%22%3A%22null%22%2C%22attr_value%22%3A%22None%22%7D%2C%7B%22attr_name_id%22%3A%222%22%2C%22attr_value_id%22%3A%22201512802%22%2C%22attr_value_unit%22%3A%22null%22%2C%22attr_name%22%3A%22Brand+Name%22%2C%22attr_value_start%22%3A%22null%22%2C%22attr_value_end%22%3A%22null%22%2C%22attr_value%22%3A%22None%22%7D%5D%2C%22multimedia%22%3A%7B%22process_customized_images%22%3A%22false%22%2C%22market_image_list%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%2C%22image_type%22%3A%221%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%2C%22image_type%22%3A%221%22%7D%5D%2C%22main_image_list%22%3A%5B%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%2C%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%5D%2C%22customized_images%22%3A%7B%7D%2C%22video_list%22%3A%5B%7B%22media_type%22%3A%22MAIN_IMAGE_VIDEO%22%2C%22poster_url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22media_id%22%3A%221100114296333%22%7D%2C%7B%22media_type%22%3A%22MAIN_IMAGE_VIDEO%22%2C%22poster_url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22media_id%22%3A%221100114296333%22%7D%5D%7D%2C%22product_info_dto%22%3A%7B%22postage_id%22%3A%221222111%22%2C%22subject_list%22%3A%5B%7B%22locale%22%3A%22en_US%22%2C%22value%22%3A%22test+1226-10%22%7D%2C%7B%22locale%22%3A%22en_US%22%2C%22value%22%3A%22test+1226-10%22%7D%5D%2C%22category_id%22%3A%22623%22%2C%22support_country_supply_price%22%3A%22false%22%2C%22locale%22%3A%22en_US%22%2C%22currency_code%22%3A%22CNY%22%7D%2C%22product_sku_list%22%3A%5B%7B%22sku_desc_property_list%22%3A%5B%7B%22sku_property_value%22%3A%22Bottle%22%2C%22sku_property_name%22%3A%22Pack+unit%22%2C%22property_value_id%22%3A%223525584%22%2C%22sku_property_id%22%3A%22400074401%22%7D%2C%7B%22sku_property_value%22%3A%22Bottle%22%2C%22sku_property_name%22%3A%22Pack+unit%22%2C%22property_value_id%22%3A%223525584%22%2C%22sku_property_id%22%3A%22400074401%22%7D%5D%2C%22package_weight_unit%22%3A%221%22%2C%22supply_price%22%3A%2245%22%2C%22package_width%22%3A%221.00%22%2C%22package_height%22%3A%221.00%22%2C%22sku_property_list%22%3A%5B%7B%22plug_parent_value_id%22%3A%22332311%22%2C%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22plug_parent_property_id%22%3A%2233%22%2C%22property_value_definition_name%22%3A%22Color+test%22%2C%22image_url_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22property_value_id%22%3A%22366%22%2C%22sku_property_id%22%3A%2214%22%7D%2C%7B%22plug_parent_value_id%22%3A%22332311%22%2C%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22plug_parent_property_id%22%3A%2233%22%2C%22property_value_definition_name%22%3A%22Color+test%22%2C%22image_url_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22property_value_id%22%3A%22366%22%2C%22sku_property_id%22%3A%2214%22%7D%5D%2C%22package_length%22%3A%221.00%22%2C%22dest_country_supply_price_list%22%3A%5B%7B%22country_code%22%3A%22ES%22%2C%22country_logistic_value%22%3A%221222%22%2C%22money_value%22%3A%221222%22%2C%22country_goods_value%22%3A%221222%22%7D%2C%7B%22country_code%22%3A%22ES%22%2C%22country_logistic_value%22%3A%221222%22%2C%22money_value%22%3A%221222%22%2C%22country_goods_value%22%3A%221222%22%7D%5D%2C%22sellable_quantity%22%3A%22233%22%2C%22package_weight%22%3A%221.00%22%2C%22glo_goods_value%22%3A%2211.11%22%2C%22glo_logistic_value%22%3A%2211.12%22%2C%22sku_code%22%3A%22eewss-ww%22%2C%22special_product_type_list%22%3A%5B%22%5B274526%5D%22%2C%22%5B274526%5D%22%5D%2C%22status%22%3A%22active%22%7D%2C%7B%22sku_desc_property_list%22%3A%5B%7B%22sku_property_value%22%3A%22Bottle%22%2C%22sku_property_name%22%3A%22Pack+unit%22%2C%22property_value_id%22%3A%223525584%22%2C%22sku_property_id%22%3A%22400074401%22%7D%2C%7B%22sku_property_value%22%3A%22Bottle%22%2C%22sku_property_name%22%3A%22Pack+unit%22%2C%22property_value_id%22%3A%223525584%22%2C%22sku_property_id%22%3A%22400074401%22%7D%5D%2C%22package_weight_unit%22%3A%221%22%2C%22supply_price%22%3A%2245%22%2C%22package_width%22%3A%221.00%22%2C%22package_height%22%3A%221.00%22%2C%22sku_property_list%22%3A%5B%7B%22plug_parent_value_id%22%3A%22332311%22%2C%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22plug_parent_property_id%22%3A%2233%22%2C%22property_value_definition_name%22%3A%22Color+test%22%2C%22image_url_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22property_value_id%22%3A%22366%22%2C%22sku_property_id%22%3A%2214%22%7D%2C%7B%22plug_parent_value_id%22%3A%22332311%22%2C%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22plug_parent_property_id%22%3A%2233%22%2C%22property_value_definition_name%22%3A%22Color+test%22%2C%22image_url_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22property_value_id%22%3A%22366%22%2C%22sku_property_id%22%3A%2214%22%7D%5D%2C%22package_length%22%3A%221.00%22%2C%22dest_country_supply_price_list%22%3A%5B%7B%22country_code%22%3A%22ES%22%2C%22country_logistic_value%22%3A%221222%22%2C%22money_value%22%3A%221222%22%2C%22country_goods_value%22%3A%221222%22%7D%2C%7B%22country_code%22%3A%22ES%22%2C%22country_logistic_value%22%3A%221222%22%2C%22money_value%22%3A%221222%22%2C%22country_goods_value%22%3A%221222%22%7D%5D%2C%22sellable_quantity%22%3A%22233%22%2C%22package_weight%22%3A%221.00%22%2C%22glo_goods_value%22%3A%2211.11%22%2C%22glo_logistic_value%22%3A%2211.12%22%2C%22sku_code%22%3A%22eewss-ww%22%2C%22special_product_type_list%22%3A%5B%22%5B274526%5D%22%2C%22%5B274526%5D%22%5D%2C%22status%22%3A%22active%22%7D%5D%2C%22package_dto%22%3A%7B%22lot_num%22%3A%221%22%2C%22package_type%22%3A%22false%22%2C%22product_unit%22%3A%22100000015%22%7D%2C%22detail_source_list%22%3A%5B%7B%22mobile_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%22234%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%2C%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%2223211%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%5D%7D%22%2C%22locale%22%3A%22en_US%22%2C%22web_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22html%5C%22%2C%5C%22html%5C%22%3A%7B%5C%22content%5C%22%3A%5C%22%5Cu003cp%5Cu003e234%5Cu003c%2Fp%5Cu003e%5C%22%7D%7D%5D%7D%22%7D%2C%7B%22mobile_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%22234%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%2C%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%2223211%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%5D%7D%22%2C%22locale%22%3A%22en_US%22%2C%22web_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22html%5C%22%2C%5C%22html%5C%22%3A%7B%5C%22content%5C%22%3A%5C%22%5Cu003cp%5Cu003e234%5Cu003c%2Fp%5Cu003e%5C%22%7D%7D%5D%7D%22%7D%5D%2C%22product_ext_dto%22%3A%7B%22manufacturer_id%22%3A%2220%22%2C%22msr_eu_id%22%3A%22270%22%2C%22aeop_qualification_struct_list%22%3A%5B%7B%22type%22%3A%22image%22%2C%22value%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS692714c7e0f5450ea5f461a308db60c1B.jpeg%22%2C%22key%22%3A%22US_FCC_Certificate%22%7D%2C%7B%22type%22%3A%22image%22%2C%22value%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS692714c7e0f5450ea5f461a308db60c1B.jpeg%22%2C%22key%22%3A%22US_FCC_Certificate%22%7D%5D%2C%22size_chart_id%22%3A%220%22%2C%22delivery_time%22%3A%227%22%2C%22ext_param%22%3A%22%7B%5C%5C%5C%22sellerSelfHsCodeForLs%5C%5C%5C%22%3A%5C%5C%5C%221234222%5C%5C%5C%22%7D%22%2C%22influencer_video_info%22%3A%7B%22influencer_video%22%3A%7B%22media_id%22%3A%22123456%22%2C%22poster_url%22%3A%22http%3A%2F%2Fimg01.taobaocdn.com%2Fbao%2Fuploaded%2FTB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg%22%7D%2C%22national_influencer_videos%22%3A%5B%7B%22country%22%3A%22ES%22%2C%22media_id%22%3A%22123456%22%2C%22poster_url%22%3A%22http%3A%2F%2Fimg01.taobaocdn.com%2Fbao%2Fuploaded%2FTB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg%22%7D%2C%7B%22country%22%3A%22ES%22%2C%22media_id%22%3A%22123456%22%2C%22poster_url%22%3A%22http%3A%2F%2Fimg01.taobaocdn.com%2Fbao%2Fuploaded%2FTB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg%22%7D%5D%7D%2C%22product_manual%22%3A%22product_manual%22%2C%22size_chart_id_list%22%3A%5B%22%5B123%2C456%5D%22%2C%22%5B123%2C456%5D%22%5D%7D%2C%22plan_id%22%3A%2212321%22%7D' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.post')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('local_service_product_dto', '{\"product_property_list\":[{\"attr_name_id\":\"2\",\"attr_value_id\":\"201512802\",\"attr_value_unit\":\"null\",\"attr_name\":\"Brand Name\",\"attr_value_start\":\"null\",\"attr_value_end\":\"null\",\"attr_value\":\"None\"},{\"attr_name_id\":\"2\",\"attr_value_id\":\"201512802\",\"attr_value_unit\":\"null\",\"attr_name\":\"Brand Name\",\"attr_value_start\":\"null\",\"attr_value_end\":\"null\",\"attr_value\":\"None\"}],\"multimedia\":{\"process_customized_images\":\"false\",\"market_image_list\":[{\"url\":\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\",\"image_type\":\"1\"},{\"url\":\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\",\"image_type\":\"1\"}],\"main_image_list\":[\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\",\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\"],\"customized_images\":{},\"video_list\":[{\"media_type\":\"MAIN_IMAGE_VIDEO\",\"poster_url\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"media_id\":\"1100114296333\"},{\"media_type\":\"MAIN_IMAGE_VIDEO\",\"poster_url\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"media_id\":\"1100114296333\"}]},\"product_info_dto\":{\"postage_id\":\"1222111\",\"subject_list\":[{\"locale\":\"en_US\",\"value\":\"test 1226-10\"},{\"locale\":\"en_US\",\"value\":\"test 1226-10\"}],\"category_id\":\"623\",\"support_country_supply_price\":\"false\",\"locale\":\"en_US\",\"currency_code\":\"CNY\"},\"product_sku_list\":[{\"sku_desc_property_list\":[{\"sku_property_value\":\"Bottle\",\"sku_property_name\":\"Pack unit\",\"property_value_id\":\"3525584\",\"sku_property_id\":\"400074401\"},{\"sku_property_value\":\"Bottle\",\"sku_property_name\":\"Pack unit\",\"property_value_id\":\"3525584\",\"sku_property_id\":\"400074401\"}],\"package_weight_unit\":\"1\",\"supply_price\":\"45\",\"package_width\":\"1.00\",\"package_height\":\"1.00\",\"sku_property_list\":[{\"plug_parent_value_id\":\"332311\",\"sku_property_value\":\"Yellow\",\"sku_image\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"sku_property_name\":\"Color\",\"plug_parent_property_id\":\"33\",\"property_value_definition_name\":\"Color test\",\"image_url_list\":[\"[]\",\"[]\"],\"property_value_id\":\"366\",\"sku_property_id\":\"14\"},{\"plug_parent_value_id\":\"332311\",\"sku_property_value\":\"Yellow\",\"sku_image\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"sku_property_name\":\"Color\",\"plug_parent_property_id\":\"33\",\"property_value_definition_name\":\"Color test\",\"image_url_list\":[\"[]\",\"[]\"],\"property_value_id\":\"366\",\"sku_property_id\":\"14\"}],\"package_length\":\"1.00\",\"dest_country_supply_price_list\":[{\"country_code\":\"ES\",\"country_logistic_value\":\"1222\",\"money_value\":\"1222\",\"country_goods_value\":\"1222\"},{\"country_code\":\"ES\",\"country_logistic_value\":\"1222\",\"money_value\":\"1222\",\"country_goods_value\":\"1222\"}],\"sellable_quantity\":\"233\",\"package_weight\":\"1.00\",\"glo_goods_value\":\"11.11\",\"glo_logistic_value\":\"11.12\",\"sku_code\":\"eewss-ww\",\"special_product_type_list\":[\"[274526]\",\"[274526]\"],\"status\":\"active\"},{\"sku_desc_property_list\":[{\"sku_property_value\":\"Bottle\",\"sku_property_name\":\"Pack unit\",\"property_value_id\":\"3525584\",\"sku_property_id\":\"400074401\"},{\"sku_property_value\":\"Bottle\",\"sku_property_name\":\"Pack unit\",\"property_value_id\":\"3525584\",\"sku_property_id\":\"400074401\"}],\"package_weight_unit\":\"1\",\"supply_price\":\"45\",\"package_width\":\"1.00\",\"package_height\":\"1.00\",\"sku_property_list\":[{\"plug_parent_value_id\":\"332311\",\"sku_property_value\":\"Yellow\",\"sku_image\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"sku_property_name\":\"Color\",\"plug_parent_property_id\":\"33\",\"property_value_definition_name\":\"Color test\",\"image_url_list\":[\"[]\",\"[]\"],\"property_value_id\":\"366\",\"sku_property_id\":\"14\"},{\"plug_parent_value_id\":\"332311\",\"sku_property_value\":\"Yellow\",\"sku_image\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"sku_property_name\":\"Color\",\"plug_parent_property_id\":\"33\",\"property_value_definition_name\":\"Color test\",\"image_url_list\":[\"[]\",\"[]\"],\"property_value_id\":\"366\",\"sku_property_id\":\"14\"}],\"package_length\":\"1.00\",\"dest_country_supply_price_list\":[{\"country_code\":\"ES\",\"country_logistic_value\":\"1222\",\"money_value\":\"1222\",\"country_goods_value\":\"1222\"},{\"country_code\":\"ES\",\"country_logistic_value\":\"1222\",\"money_value\":\"1222\",\"country_goods_value\":\"1222\"}],\"sellable_quantity\":\"233\",\"package_weight\":\"1.00\",\"glo_goods_value\":\"11.11\",\"glo_logistic_value\":\"11.12\",\"sku_code\":\"eewss-ww\",\"special_product_type_list\":[\"[274526]\",\"[274526]\"],\"status\":\"active\"}],\"package_dto\":{\"lot_num\":\"1\",\"package_type\":\"false\",\"product_unit\":\"100000015\"},\"detail_source_list\":[{\"mobile_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"234\\\",\\\"class\\\":\\\"body\\\"}]},{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"23211\\\",\\\"class\\\":\\\"body\\\"}]}]}\",\"locale\":\"en_US\",\"web_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"html\\\",\\\"html\\\":{\\\"content\\\":\\\"\\u003cp\\u003e234\\u003c/p\\u003e\\\"}}]}\"},{\"mobile_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"234\\\",\\\"class\\\":\\\"body\\\"}]},{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"23211\\\",\\\"class\\\":\\\"body\\\"}]}]}\",\"locale\":\"en_US\",\"web_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"html\\\",\\\"html\\\":{\\\"content\\\":\\\"\\u003cp\\u003e234\\u003c/p\\u003e\\\"}}]}\"}],\"product_ext_dto\":{\"manufacturer_id\":\"20\",\"msr_eu_id\":\"270\",\"aeop_qualification_struct_list\":[{\"type\":\"image\",\"value\":\"https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg\",\"key\":\"US_FCC_Certificate\"},{\"type\":\"image\",\"value\":\"https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg\",\"key\":\"US_FCC_Certificate\"}],\"size_chart_id\":\"0\",\"delivery_time\":\"7\",\"ext_param\":\"{\\\\\\\"sellerSelfHsCodeForLs\\\\\\\":\\\\\\\"1234222\\\\\\\"}\",\"influencer_video_info\":{\"influencer_video\":{\"media_id\":\"123456\",\"poster_url\":\"http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg\"},\"national_influencer_videos\":[{\"country\":\"ES\",\"media_id\":\"123456\",\"poster_url\":\"http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg\"},{\"country\":\"ES\",\"media_id\":\"123456\",\"poster_url\":\"http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg\"}]},\"product_manual\":\"product_manual\",\"size_chart_id_list\":[\"[123,456]\",\"[123,456]\"]},\"plan_id\":\"12321\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "code": "0",
  "success": "true",
  "product_id": "1005005099869857",
  "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `CHK_ORIGIN_ATTR_VALUE_REQUIRED_VALIDATOR` | The required attribute value {0} of the product cannot be empty, please fill it in as required | The required attribute in the error message is not filled in. Please obtain the category attribute and pass the required attribute information |
