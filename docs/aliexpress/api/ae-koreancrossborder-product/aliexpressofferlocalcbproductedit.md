# AE - Local Crossborder - product edit

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-KoreanCrossborder-Product
- **docId**: 1744

## Overview

AE Local Crossborder product edit

- **Last modified**: 2024-11-19 20:37:12
- **Views**: 1747
- **Auth type**: 1
- **Path**: `aliexpress.offer.local.cb.product.edit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | String | yes | Channel (can be queried in this API: global.seller.relation.query) |
| `channel_seller_id` | Number | yes | Channel seller id (can be queried in this API: global.seller.relation.query), please use the overseas hosted store channel_seller_id with business_type = AE_GLOBAL |
| `local_cb_product_dto` | Object | yes | Product Model |
| `local_cb_product_dto.product_info_dto` | Object | yes | Basic information of the product |
| `local_cb_product_dto.product_info_dto.subject_list` | Object[] | yes | Product title |
| `local_cb_product_dto.product_info_dto.subject_list.locale` | String | yes | language |
| `local_cb_product_dto.product_info_dto.subject_list.value` | String | yes | Multilingual title content |
| `local_cb_product_dto.product_info_dto.postage_id` | Number | yes | Shipping strategy id |
| `local_cb_product_dto.product_info_dto.product_id` | Number | yes | product id |
| `local_cb_product_dto.product_info_dto.locale` | String | yes | Product original language |
| `local_cb_product_dto.product_info_dto.currency_code` | String | no | Currency unit. If this value is not provided, it will default to "USD"; non-Russian sellers do not need to provide this attribute value. For Russian overseas sellers, this unit value must be provided, such as: "RUB". |
| `local_cb_product_dto.product_info_dto.category_id` | Number | yes | Category ID |
| `local_cb_product_dto.product_ext_dto` | Object | yes | Extended Information |
| `local_cb_product_dto.product_ext_dto.delivery_time` | Number | yes | Delivery period, the delivery time promised by the merchant |
| `local_cb_product_dto.product_ext_dto.group_id` | Number | no | product group id |
| `local_cb_product_dto.product_ext_dto.manufacturer_id` | Number | no | manufacturer id |
| `local_cb_product_dto.product_ext_dto.size_chart_id_list` | Number[] | no | List of size template IDs associated with the product |
| `local_cb_product_dto.product_ext_dto.reduce_strategy` | String | no | stock reduce straregy.  place_order_withhold / payment_success_deduct |
| `local_cb_product_dto.product_ext_dto.size_chart_id` | Number | no | The size template ID associated with the product |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list` | Object[] | no | Qualification Information |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.type` | String | no | Qualification information type: "image", "text" |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.value` | String | no | Specific qualification information: image link or text |
| `local_cb_product_dto.product_ext_dto.aeop_qualification_struct_list.key` | String | no | Qualification information key, the key under each category is different, please call the qualification information query interface first: aliexpress.category.qualifications.list, query the corresponding key and type |
| `local_cb_product_dto.product_ext_dto.msr_eu_id` | Number | no | EU responsible person ID, you need to call the query EU responsible person list interface: aliexpress.category.eu.responsible.persons.list, to get the corresponding EU responsible person list |
| `local_cb_product_dto.product_ext_dto.bulk_info` | Object | no | Wholesale price info |
| `local_cb_product_dto.product_ext_dto.bulk_info.bulk_discount` | Number | yes | min wholesale num. [2~100000], bulk_order&bulk_discount should be both nonnull or both empty |
| `local_cb_product_dto.product_ext_dto.bulk_info.bulk_order` | Number | yes | wholesale discount percentage. integer required . [1~99], bulk_order&bulk_discount should be both nonnull or both empty |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration` | Object | no | price configuation by nation. null will not change anything, empty object will delete this configuration. |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration.configuration_data` | String | yes | json格式的分国家定价规则数据: 1)基于基准价格按比例配置的数据格式：[{"shiptoCountry":"US","percentage":"5"},{"shiptoCountry":"RU","percentage":"-2"}]；其中shiptoCountry：两位的ISO国家编码，percentage：相对于基准价的调价比例（百分比整数，支持负数） [{"absoluteQuoteMap":{"14:173":"1.0"},"shiptoCountry":"RU"},{"absoluteQuoteMap":{"14:173":"2.0"},"shiptoCountry":"US"}] 其中shiptoCountry：ISO两位的国家编码（例如：RU US KR etc.) absoluteQuoteMap：价格调整信息，为map结构，其中的key为商品查询sku中的id字段，示例为" ", "14:173", "14:173;3:2034781"； 值则为具体的按照configuration_type设置的数据 |
| `local_cb_product_dto.product_ext_dto.aeop_national_quote_configuration.configuration_type` | String | yes | price configuation type: percentage：modify price by percentage(negative rate supported but >= -50); relative : modify price by add a delta price(negative supported); absolute：modify value to this fixed price |
| `local_cb_product_dto.product_property_list` | Object[] | yes | Product attribute list |
| `local_cb_product_dto.product_property_list.attr_value_start` | String | no | Attribute value interval starts |
| `local_cb_product_dto.product_property_list.attr_value_id` | Number | no | Attribute value id |
| `local_cb_product_dto.product_property_list.attr_value_end` | String | no | Attribute value interval ends |
| `local_cb_product_dto.product_property_list.attr_value` | String | no | Attribute Value Name |
| `local_cb_product_dto.product_property_list.attr_value_unit` | String | no | Attribute Unit |
| `local_cb_product_dto.product_property_list.attr_name` | String | no | Property Name |
| `local_cb_product_dto.product_property_list.attr_name_id` | Number | no | Attribute id |
| `local_cb_product_dto.detail_source_list` | Object[] | yes | Detailed description list |
| `local_cb_product_dto.detail_source_list.mobile_detail` | String | no | For detailed description of the mobile terminal, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_cb_product_dto.detail_source_list.locale` | String | yes | Detailed language: en_US |
| `local_cb_product_dto.detail_source_list.web_detail` | String | yes | PC-side detailed description content, please note!!! For the verification rules of PC-side detailed description content: the number of related modules (relation) is at most 1, and the total number of information modules under PC-side detailed description is at most 3. When type="html" and its content contains related modules (relation) or custom modules (custom), the related modules and custom modules will also be counted. Please check whether there are related modules (relation) and custom modules (custom) in the "html" module. Please do a pre-check to avoid repeated counting. For the specific format, please refer to: https://open.aliexpress.com/doc/doc.htm#/?docId=725 |
| `local_cb_product_dto.multimedia` | Object | yes | Media Information |
| `local_cb_product_dto.multimedia.video_list` | Object[] | no | Video Information |
| `local_cb_product_dto.multimedia.video_list.poster_url` | String | yes | Video Cover |
| `local_cb_product_dto.multimedia.video_list.media_type` | String | yes | Video type: MAIN_IMAGE_VIDEO |
| `local_cb_product_dto.multimedia.video_list.media_id` | Number | yes | Media ID, obtained through the media center interface |
| `local_cb_product_dto.multimedia.market_image_list` | Object[] | no | Marketing diagram list |
| `local_cb_product_dto.multimedia.market_image_list.image_type` | Number | yes | 1: represents a long image, the size is 750*1000; 2: represents a square image, the size is 800*800 |
| `local_cb_product_dto.multimedia.market_image_list.url` | String | yes | Marketing Image URL |
| `local_cb_product_dto.multimedia.main_image_list` | String[] | yes | Product main image list |
| `local_cb_product_dto.product_sku_list` | Object[] | yes | sku list |
| `local_cb_product_dto.product_sku_list.ipm_sku_stock` | Number | yes | sku stock |
| `local_cb_product_dto.product_sku_list.shipto_country` | String | no | ISO national code |
| `local_cb_product_dto.product_sku_list.discount_price` | String | no | sku discount price by national customized |
| `local_cb_product_dto.product_sku_list.ext_param` | String | no | Extra info. Pass "category_forecast" if invoked that api |
| `local_cb_product_dto.product_sku_list.sku_price` | String | yes | sku price |
| `local_cb_product_dto.product_sku_list.sku_discount_price` | String | no | sku discount price |
| `local_cb_product_dto.product_sku_list.ean_code` | String | no | eanCode |
| `local_cb_product_dto.product_sku_list.sku_property_list` | Object[] | no | sku property list |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_value` | String | no | Sales attribute value |
| `local_cb_product_dto.product_sku_list.sku_property_list.image_url_list` | String[] | no | sku picture list for category [Women's Cloth].Only 3:4 & jpg,png,jpeg supported. |
| `local_cb_product_dto.product_sku_list.sku_property_list.property_value_id` | Number | yes | Sales attribute value id |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_name` | String | no | Sales attribute name |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_property_id` | Number | yes | Sales attribute id |
| `local_cb_product_dto.product_sku_list.sku_property_list.property_value_definition_name` | String | no | customized property name |
| `local_cb_product_dto.product_sku_list.sku_property_list.sku_image` | String | no | sku picture |
| `local_cb_product_dto.product_sku_list.id` | String | yes | sku id. format: sku_property_id:sku_property_value_id .no need if category not changed, required if use customized property |
| `local_cb_product_dto.product_sku_list.currency_code` | String | no | Currency unit. If this value is not provided, it will default to "USD"; non-Russian sellers do not need to provide this attribute value. For Russian overseas sellers, this unit value must be provided, such as: "RUB". |
| `local_cb_product_dto.product_sku_list.barcode` | String | no | barcode |
| `local_cb_product_dto.product_sku_list.sku_code` | String | no | sku code |
| `local_cb_product_dto.package_dto` | Object | yes | Package Information |
| `local_cb_product_dto.package_dto.package_length` | String | yes | package length. cm |
| `local_cb_product_dto.package_dto.product_unit` | Number | no | Product Unit |
| `local_cb_product_dto.package_dto.package_type` | Boolean | no | Package sales: true Non-package sales: false |
| `local_cb_product_dto.package_dto.add_unit` | Number | no | required if isPackSell=true freight fee increase per %thisValue num. Range:[1-1000] |
| `local_cb_product_dto.package_dto.base_unit` | Number | no | required if isPackSell=true freight fee won't increase below this value  range:[1-1000] |
| `local_cb_product_dto.package_dto.add_weight` | String | no | required if isPackSell=true freight weight increase %thisValue per add_unit num.Range:[0.001-500.000](KG) ,Keep three decimal places and use a carry system  |
| `local_cb_product_dto.package_dto.package_height` | String | yes | package height. cm |
| `local_cb_product_dto.package_dto.gross_weight` | String | yes | gross weight of product. kg |
| `local_cb_product_dto.package_dto.is_pack_sell` | Boolean | no | is customized weight calculate |
| `local_cb_product_dto.package_dto.lot_num` | Number | no | Quantity per Pack |
| `local_cb_product_dto.package_dto.package_width` | String | yes | package width. cm |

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
| `product_id` | Number | yes | product id |
| `success` | Boolean | yes | Request result: success, failure |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.local.cb.product.edit' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051568516' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'channel=AE_GLOBAL' \
-d 'channel_seller_id=6046768601' \
-d 'local_cb_product_dto=%7B%22product_property_list%22%3A%5B%7B%22attr_name_id%22%3A%222%22%2C%22attr_value_id%22%3A%22201512802%22%2C%22attr_value_unit%22%3A%22null%22%2C%22attr_name%22%3A%22Brand+Name%22%2C%22attr_value_start%22%3A%22null%22%2C%22attr_value_end%22%3A%22null%22%2C%22attr_value%22%3A%22None%22%7D%2C%7B%22attr_name_id%22%3A%222%22%2C%22attr_value_id%22%3A%22201512802%22%2C%22attr_value_unit%22%3A%22null%22%2C%22attr_name%22%3A%22Brand+Name%22%2C%22attr_value_start%22%3A%22null%22%2C%22attr_value_end%22%3A%22null%22%2C%22attr_value%22%3A%22None%22%7D%5D%2C%22multimedia%22%3A%7B%22market_image_list%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%2C%22image_type%22%3A%221%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%22%2C%22image_type%22%3A%221%22%7D%5D%2C%22main_image_list%22%3A%5B%22%5B%5C%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%5C%22%5D%22%2C%22%5B%5C%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FSf2c7d4ef79f641369d84fbf26892ef58T.jpg%5C%22%5D%22%5D%2C%22video_list%22%3A%5B%7B%22media_type%22%3A%22MAIN_IMAGE_VIDEO%22%2C%22poster_url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22media_id%22%3A%221100114296333%22%7D%2C%7B%22media_type%22%3A%22MAIN_IMAGE_VIDEO%22%2C%22poster_url%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS4540056e6a1a4128902e0791eb28221af.jpg%22%2C%22media_id%22%3A%221100114296333%22%7D%5D%7D%2C%22product_info_dto%22%3A%7B%22postage_id%22%3A%221222111%22%2C%22subject_list%22%3A%5B%7B%22locale%22%3A%22ko_KR%22%2C%22value%22%3A%22test+1226-10%22%7D%2C%7B%22locale%22%3A%22ko_KR%22%2C%22value%22%3A%22test+1226-10%22%7D%5D%2C%22category_id%22%3A%22349%22%2C%22product_id%22%3A%221001231321%22%2C%22locale%22%3A%22ko_KR%22%2C%22currency_code%22%3A%22USD%22%7D%2C%22product_sku_list%22%3A%5B%7B%22sku_discount_price%22%3A%229.98%22%2C%22sku_property_list%22%3A%5B%7B%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22http%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22property_value_definition_name%22%3A%22Random+Color%22%2C%22image_url_list%22%3A%5B%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%2C%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%5D%2C%22property_value_id%22%3A%2223123444%22%2C%22sku_property_id%22%3A%2214%22%7D%2C%7B%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22http%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22property_value_definition_name%22%3A%22Random+Color%22%2C%22image_url_list%22%3A%5B%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%2C%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%5D%2C%22property_value_id%22%3A%2223123444%22%2C%22sku_property_id%22%3A%2214%22%7D%5D%2C%22discount_price%22%3A%229.09%22%2C%22sku_price%22%3A%2219.05%22%2C%22ipm_sku_stock%22%3A%2220%22%2C%22ext_param%22%3A%22%7B+++++%5C%22category_forecast%5C%22%3A%5C%22100000015%3B100000014%3B100000013%3B100000012%3B100000011%3B100000010%5C%22+%7D%22%2C%22ean_code%22%3A%2212345678%22%2C%22id%22%3A%22200000182%3A193%3B200007763%3A201336100%22%2C%22barcode%22%3A%22AEfgsdg334%22%2C%22sku_code%22%3A%22AB-223023%22%2C%22currency_code%22%3A%22USD%22%2C%22shipto_country%22%3A%22FR%22%7D%2C%7B%22sku_discount_price%22%3A%229.98%22%2C%22sku_property_list%22%3A%5B%7B%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22http%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22property_value_definition_name%22%3A%22Random+Color%22%2C%22image_url_list%22%3A%5B%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%2C%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%5D%2C%22property_value_id%22%3A%2223123444%22%2C%22sku_property_id%22%3A%2214%22%7D%2C%7B%22sku_property_value%22%3A%22Yellow%22%2C%22sku_image%22%3A%22http%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%22%2C%22sku_property_name%22%3A%22Color%22%2C%22property_value_definition_name%22%3A%22Random+Color%22%2C%22image_url_list%22%3A%5B%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%2C%22%5Bhttp%3A%2F%2Fae01.alicdn.com%2Fkf%2FHTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg%5D%22%5D%2C%22property_value_id%22%3A%2223123444%22%2C%22sku_property_id%22%3A%2214%22%7D%5D%2C%22discount_price%22%3A%229.09%22%2C%22sku_price%22%3A%2219.05%22%2C%22ipm_sku_stock%22%3A%2220%22%2C%22ext_param%22%3A%22%7B+++++%5C%22category_forecast%5C%22%3A%5C%22100000015%3B100000014%3B100000013%3B100000012%3B100000011%3B100000010%5C%22+%7D%22%2C%22ean_code%22%3A%2212345678%22%2C%22id%22%3A%22200000182%3A193%3B200007763%3A201336100%22%2C%22barcode%22%3A%22AEfgsdg334%22%2C%22sku_code%22%3A%22AB-223023%22%2C%22currency_code%22%3A%22USD%22%2C%22shipto_country%22%3A%22FR%22%7D%5D%2C%22package_dto%22%3A%7B%22package_width%22%3A%2220%22%2C%22lot_num%22%3A%221%22%2C%22add_weight%22%3A%223.2%22%2C%22package_height%22%3A%2240%22%2C%22add_unit%22%3A%2221%22%2C%22package_length%22%3A%2230%22%2C%22package_type%22%3A%22false%22%2C%22gross_weight%22%3A%226.4%22%2C%22product_unit%22%3A%22100000015%22%2C%22base_unit%22%3A%221%22%2C%22is_pack_sell%22%3A%22false%22%7D%2C%22detail_source_list%22%3A%5B%7B%22mobile_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%22234%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%2C%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%2223211%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%5D%7D%22%2C%22locale%22%3A%22en_US%22%2C%22web_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22html%5C%22%2C%5C%22html%5C%22%3A%7B%5C%22content%5C%22%3A%5C%22%5Cu003cp%5Cu003e234%5Cu003c%2Fp%5Cu003e%5C%22%7D%7D%5D%7D%22%7D%2C%7B%22mobile_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%22234%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%2C%7B%5C%22type%5C%22%3A%5C%22text%5C%22%2C%5C%22texts%5C%22%3A%5B%7B%5C%22content%5C%22%3A%5C%2223211%5C%22%2C%5C%22class%5C%22%3A%5C%22body%5C%22%7D%5D%7D%5D%7D%22%2C%22locale%22%3A%22en_US%22%2C%22web_detail%22%3A%22%7B%5C%22version%5C%22%3A%5C%222.0.0%5C%22%2C%5C%22moduleList%5C%22%3A%5B%7B%5C%22type%5C%22%3A%5C%22html%5C%22%2C%5C%22html%5C%22%3A%7B%5C%22content%5C%22%3A%5C%22%5Cu003cp%5Cu003e234%5Cu003c%2Fp%5Cu003e%5C%22%7D%7D%5D%7D%22%7D%5D%2C%22product_ext_dto%22%3A%7B%22manufacturer_id%22%3A%222992%22%2C%22msr_eu_id%22%3A%22-2%22%2C%22bulk_info%22%3A%7B%22bulk_discount%22%3A%225%22%2C%22bulk_order%22%3A%2280%22%7D%2C%22group_id%22%3A%222312%22%2C%22aeop_qualification_struct_list%22%3A%5B%7B%22type%22%3A%22image%22%2C%22value%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS692714c7e0f5450ea5f461a308db60c1B.jpeg%22%2C%22key%22%3A%22US_FCC_Certificate%22%7D%2C%7B%22type%22%3A%22image%22%2C%22value%22%3A%22https%3A%2F%2Fae04.alicdn.com%2Fkf%2FS692714c7e0f5450ea5f461a308db60c1B.jpeg%22%2C%22key%22%3A%22US_FCC_Certificate%22%7D%5D%2C%22reduce_strategy%22%3A%22place_order_withhold%22%2C%22size_chart_id%22%3A%220%22%2C%22delivery_time%22%3A%227%22%2C%22aeop_national_quote_configuration%22%3A%7B%22configuration_data%22%3A%22%5B%7B%5C%22shiptoCountry%5C%22%3A%5C%22US%5C%22%2C%5C%22percentage%5C%22%3A%5C%225%5C%22%7D%2C%7B%5C%22shiptoCountry%5C%22%3A%5C%22RU%5C%22%2C%5C%22percentage%5C%22%3A%5C%22-2%5C%22%7D%5D%22%2C%22configuration_type%22%3A%22absolute%22%7D%2C%22size_chart_id_list%22%3A%5B%22%5B123%2C456%5D%22%2C%22%5B123%2C456%5D%22%5D%7D%7D' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.local.cb.product.edit')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('channel_seller_id', '6046768601')
request.add_api_param('local_cb_product_dto', '{\"product_property_list\":[{\"attr_name_id\":\"2\",\"attr_value_id\":\"201512802\",\"attr_value_unit\":\"null\",\"attr_name\":\"Brand Name\",\"attr_value_start\":\"null\",\"attr_value_end\":\"null\",\"attr_value\":\"None\"},{\"attr_name_id\":\"2\",\"attr_value_id\":\"201512802\",\"attr_value_unit\":\"null\",\"attr_name\":\"Brand Name\",\"attr_value_start\":\"null\",\"attr_value_end\":\"null\",\"attr_value\":\"None\"}],\"multimedia\":{\"market_image_list\":[{\"url\":\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\",\"image_type\":\"1\"},{\"url\":\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\",\"image_type\":\"1\"}],\"main_image_list\":[\"[\\\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\\\"]\",\"[\\\"https://ae04.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg\\\"]\"],\"video_list\":[{\"media_type\":\"MAIN_IMAGE_VIDEO\",\"poster_url\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"media_id\":\"1100114296333\"},{\"media_type\":\"MAIN_IMAGE_VIDEO\",\"poster_url\":\"https://ae04.alicdn.com/kf/S4540056e6a1a4128902e0791eb28221af.jpg\",\"media_id\":\"1100114296333\"}]},\"product_info_dto\":{\"postage_id\":\"1222111\",\"subject_list\":[{\"locale\":\"ko_KR\",\"value\":\"test 1226-10\"},{\"locale\":\"ko_KR\",\"value\":\"test 1226-10\"}],\"category_id\":\"349\",\"product_id\":\"1001231321\",\"locale\":\"ko_KR\",\"currency_code\":\"USD\"},\"product_sku_list\":[{\"sku_discount_price\":\"9.98\",\"sku_property_list\":[{\"sku_property_value\":\"Yellow\",\"sku_image\":\"http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg\",\"sku_property_name\":\"Color\",\"property_value_definition_name\":\"Random Color\",\"image_url_list\":[\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\",\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\"],\"property_value_id\":\"23123444\",\"sku_property_id\":\"14\"},{\"sku_property_value\":\"Yellow\",\"sku_image\":\"http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg\",\"sku_property_name\":\"Color\",\"property_value_definition_name\":\"Random Color\",\"image_url_list\":[\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\",\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\"],\"property_value_id\":\"23123444\",\"sku_property_id\":\"14\"}],\"discount_price\":\"9.09\",\"sku_price\":\"19.05\",\"ipm_sku_stock\":\"20\",\"ext_param\":\"{     \\\"category_forecast\\\":\\\"100000015;100000014;100000013;100000012;100000011;100000010\\\" }\",\"ean_code\":\"12345678\",\"id\":\"200000182:193;200007763:201336100\",\"barcode\":\"AEfgsdg334\",\"sku_code\":\"AB-223023\",\"currency_code\":\"USD\",\"shipto_country\":\"FR\"},{\"sku_discount_price\":\"9.98\",\"sku_property_list\":[{\"sku_property_value\":\"Yellow\",\"sku_image\":\"http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg\",\"sku_property_name\":\"Color\",\"property_value_definition_name\":\"Random Color\",\"image_url_list\":[\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\",\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\"],\"property_value_id\":\"23123444\",\"sku_property_id\":\"14\"},{\"sku_property_value\":\"Yellow\",\"sku_image\":\"http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg\",\"sku_property_name\":\"Color\",\"property_value_definition_name\":\"Random Color\",\"image_url_list\":[\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\",\"[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]\"],\"property_value_id\":\"23123444\",\"sku_property_id\":\"14\"}],\"discount_price\":\"9.09\",\"sku_price\":\"19.05\",\"ipm_sku_stock\":\"20\",\"ext_param\":\"{     \\\"category_forecast\\\":\\\"100000015;100000014;100000013;100000012;100000011;100000010\\\" }\",\"ean_code\":\"12345678\",\"id\":\"200000182:193;200007763:201336100\",\"barcode\":\"AEfgsdg334\",\"sku_code\":\"AB-223023\",\"currency_code\":\"USD\",\"shipto_country\":\"FR\"}],\"package_dto\":{\"package_width\":\"20\",\"lot_num\":\"1\",\"add_weight\":\"3.2\",\"package_height\":\"40\",\"add_unit\":\"21\",\"package_length\":\"30\",\"package_type\":\"false\",\"gross_weight\":\"6.4\",\"product_unit\":\"100000015\",\"base_unit\":\"1\",\"is_pack_sell\":\"false\"},\"detail_source_list\":[{\"mobile_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"234\\\",\\\"class\\\":\\\"body\\\"}]},{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"23211\\\",\\\"class\\\":\\\"body\\\"}]}]}\",\"locale\":\"en_US\",\"web_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"html\\\",\\\"html\\\":{\\\"content\\\":\\\"\\u003cp\\u003e234\\u003c/p\\u003e\\\"}}]}\"},{\"mobile_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"234\\\",\\\"class\\\":\\\"body\\\"}]},{\\\"type\\\":\\\"text\\\",\\\"texts\\\":[{\\\"content\\\":\\\"23211\\\",\\\"class\\\":\\\"body\\\"}]}]}\",\"locale\":\"en_US\",\"web_detail\":\"{\\\"version\\\":\\\"2.0.0\\\",\\\"moduleList\\\":[{\\\"type\\\":\\\"html\\\",\\\"html\\\":{\\\"content\\\":\\\"\\u003cp\\u003e234\\u003c/p\\u003e\\\"}}]}\"}],\"product_ext_dto\":{\"manufacturer_id\":\"2992\",\"msr_eu_id\":\"-2\",\"bulk_info\":{\"bulk_discount\":\"5\",\"bulk_order\":\"80\"},\"group_id\":\"2312\",\"aeop_qualification_struct_list\":[{\"type\":\"image\",\"value\":\"https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg\",\"key\":\"US_FCC_Certificate\"},{\"type\":\"image\",\"value\":\"https://ae04.alicdn.com/kf/S692714c7e0f5450ea5f461a308db60c1B.jpeg\",\"key\":\"US_FCC_Certificate\"}],\"reduce_strategy\":\"place_order_withhold\",\"size_chart_id\":\"0\",\"delivery_time\":\"7\",\"aeop_national_quote_configuration\":{\"configuration_data\":\"[{\\\"shiptoCountry\\\":\\\"US\\\",\\\"percentage\\\":\\\"5\\\"},{\\\"shiptoCountry\\\":\\\"RU\\\",\\\"percentage\\\":\\\"-2\\\"}]\",\"configuration_type\":\"absolute\"},\"size_chart_id_list\":[\"[123,456]\",\"[123,456]\"]}}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "code": "0",
  "success": "true",
  "product_id": "10020301310",
  "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `CHK_ORIGIN_ATTR_VALUE_REQUIRED_VALIDATOR` | The required attribute value of the product cannot be empty, please fill it in as required | The required attribute in the error message is not filled in. Please obtain the category attribute and pass the required attribute information |
| `CHK_LOCK_FIELD_CAN_NOT_EDIT` | Please do not edit this field | The product information revealed by the error message is currently non editable. Please do not edit it |
| `5000000002` | The category has taken this attribute offline, do not pass this field | The category has taken this attribute offline, do not pass this field |
