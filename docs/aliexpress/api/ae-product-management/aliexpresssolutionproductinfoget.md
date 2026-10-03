# Get Single Product Info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 772

## Overview

Get Single Product Info

- **Last modified**: 2022-04-12 10:40:24
- **Views**: 10390
- **Auth type**: 1
- **Path**: `aliexpress.solution.product.info.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | no | product ID |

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
| `result` | Object | no | result |
| `result.influencer_video_info` | Object | no | influencer video info |
| `result.influencer_video_info.influencer_video` | Object | no | default influencer video |
| `result.influencer_video_info.influencer_video.media_id` | Number | no | Video ID |
| `result.influencer_video_info.influencer_video.poster_url` | String | no | Poster image URL |
| `result.influencer_video_info.national_influencer_videos` | Object[] | no | national influencer video |
| `result.influencer_video_info.national_influencer_videos.media_id` | Number | no | Video ID |
| `result.influencer_video_info.national_influencer_videos.poster_url` | String | no | Poster image URL |
| `result.influencer_video_info.national_influencer_videos.country` | String | no | country |
| `result.item_qualifications` | Object[] | no | refer to the preparation period of merchant before the package could be dispatched to the customer. |
| `result.item_qualifications.key` | String | no | Qualification information key, the key under each category is not the same, please call the qualification information query interface: aliexpress.category.qualifications.list, query the key and type of the corresponding |
| `result.item_qualifications.type` | String | no | Qualification information type : "image", "text" |
| `result.item_qualifications.value` | String | no | Specific qualification information: image link or text |
| `result.multi_country_main_images` | Object[] | no | Only available for polish seller right now!!! This parameter is used to set different product main images in various countries |
| `result.multi_country_main_images.country_code` | String | no | country code |
| `result.multi_country_main_images.main_image_urls` | String | no | main image of on single country |
| `result.msr_eu_id` | Number | no | EU responsible person ID |
| `result.manufacturer_id` | Number | no | manufacturer id |
| `result.store_delivery_type` | String | no | "storePickup" indicates in-store pickup and is a required field. It can support multiple values, separated by commas. "homeDelivery" indicates home delivery. Only for Saudi Arabia seller |
| `result.weight_unit` | String | no | weight unit of item. pound or ounce (This field right now is only available for us seller)) 1 represents pound and 2 represents ounce. |
| `result.shipping_priority` | String | no | Shipping priority, only valid for DBS whitelist merchants, default DBA |
| `result.shipping_warehouse` | String | no | chosen shipping warehouse country |
| `result.product_manual` | String | no | 商品说明书 |
| `result.aeop_ae_product_propertys` | Object[] | no | Product properties |
| `result.aeop_ae_product_propertys.attr_name` | String | no | Customized attribute name |
| `result.aeop_ae_product_propertys.attr_name_id` | Number | no | Attribute Name ID |
| `result.aeop_ae_product_propertys.attr_value` | String | no | Customized attribute value |
| `result.aeop_ae_product_propertys.attr_value_id` | Number | no | Attribute Value ID |
| `result.aeop_ae_product_propertys.attr_value_unit` | String | no | unit of customized attribute value |
| `result.aeop_ae_product_s_k_us` | Object[] | no | List for multiple skus of the product, expressed in json format. |
| `result.aeop_ae_product_s_k_us.active` | Boolean | no | whether the sku is available for sale, true means it is available for sale, false means it is not available for sale |
| `result.aeop_ae_product_s_k_us.aeop_sku_desc_property_list` | Object[] | no | sku description attribute list, you can use this API to query whether the current category supports  desc attributes: aliexpress.category.redefining.getchildattributesresultbypostcateidandpath |
| `result.aeop_ae_product_s_k_us.aeop_sku_desc_property_list.property_value_id` | Number | no | desc attribute value id |
| `result.aeop_ae_product_s_k_us.aeop_sku_desc_property_list.sku_property_id` | Number | no | desc attribute name id |
| `result.aeop_ae_product_s_k_us.aeop_sku_desc_property_list.sku_property_name` | String | no | desc attribute name |
| `result.aeop_ae_product_s_k_us.aeop_sku_desc_property_list.sku_property_value` | String | no | desc attribute value |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list` | Object[] | no | List of SKU attributes |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.sku_property_name` | String | no | sku sale property name |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.sku_property_value` | String | no | sku sale property value |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.sku_image_list` | String | no | image list of sku ,Limit 8 images, cannot be used at the same time with sku_image |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.property_value_definition_name` | String | no | Customized attribute value name |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.property_value_id` | Number | no | SKU attribute value id |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.sku_image` | String | no | Self-defined image url for this sku. |
| `result.aeop_ae_product_s_k_us.aeop_s_k_u_property_list.sku_property_id` | Number | no | SKU attribute name id |
| `result.aeop_ae_product_s_k_us.barcode` | String | no | all of warehouse goods will return barcode |
| `result.aeop_ae_product_s_k_us.currency_code` | String | no | The Currency code. "USD" will be used as the default value if this information is not provided; Currency code is mandatory for Russian sellers(RUB) and Spanish sellers(EUR). |
| `result.aeop_ae_product_s_k_us.id` | String | no | SKU ID. Can uniquely represent a SKU within a product range. |
| `result.aeop_ae_product_s_k_us.ipm_sku_stock` | Number | no | Ranges from 1 to 999999 for one sku. The total stock of the entire product within multiple skus should also be in the range of 1 to 999999. |
| `result.aeop_ae_product_s_k_us.sku_code` | String | no | Sku merchant code from the seller's system. Format: alphanumeric, length 20, does not contain spaces greater than and less than sign. If you only fill in the product price and product code, you need to create a complete SKU record submission, otherwise the product code can not be saved. The system will consider that only the retail price is submitted, but no SKU, resulting in product editing is not saved. |
| `result.aeop_ae_product_s_k_us.sku_price` | String | no | Sku price. Value range: 0.01-100000; Such as: 200.07 means 200 US dollars 7 cents(if other currency_code is used, referring to the corresponding price in that currency, e.g., 200.07 Euros). |
| `result.aeop_ae_product_s_k_us.sku_stock` | Boolean | no | True means stock available for the sku, false means out of stock. The stock of at least one should be available. |
| `result.aeop_ae_product_s_k_us.sku_discount_price` | String | no | SKU discount price, also called sale price, value range: 0.01 - 100000. |
| `result.aeop_ae_product_s_k_us.ean_code` | String | no | EAN, or EAN13, stands for International Article Number (originally European Article Number). It is an extension of the UPC codes and you'll find them as barcodes on most everyday products. Sometimes the barcode is also called GTIN or GTIN13 (Global Trade Identifier) |
| `result.base_unit` | Number | no | Required when is_pack_sell equals to true. It means no additional freight will be charged when the number of pieces to be purchased is under the base unit. Value range: 1-1000. |
| `result.bulk_discount` | Number | no | Bulk discount for wholesale. It must be multiplied by 100 and selected and saved as integer. Value range: 1-99. Note: It is discount, other than discount rate. For example, if the discount is 68, it should be selected and saved as 32. bulk_order and bulk_discount must have value or have no value simultaneously. |
| `result.bulk_order` | Number | no | Minimum bulk for wholesale. Value range: 2-100000. bulk_order and bulk_discount must have value or have no value simultaneously. |
| `result.category_id` | Number | no | Product category ID. It must be leaf category to be obtained from the category interface. |
| `result.currency_code` | String | no | the Currency code. "USD" will be used as the default value if this information is not provided; Currency code is mandatory for Russian sellers and Spanish sellers. For Russian sellers, RUB should be filled in while EUR for Spanish sellers. |
| `result.delivery_time` | Number | no | Stocking period. Value range: 1-60; Unit: day(s). Referring to the preparation time before the order could be dispatched. |
| `result.detail` | String | no | Deprecated, please use multi_language_description_list |
| `result.freight_template_id` | Number | no | shipping template id |
| `result.gmt_create` | String | no | created time |
| `result.gmt_modified` | String | no | modified time |
| `result.gross_weight` | String | no | Product gross weight. Range value: 0.001-500.000, reserving three decimal places and applying scale; Unit: kilogram(s). |
| `result.group_id` | Number | no | Group ID that the product belongs to. |
| `result.group_ids` | Number[] | no | All the groups that the product belongs to. |
| `result.image_u_r_ls` | String | no | image urls for the product |
| `result.is_pack_sell` | Boolean | no | Whether customized weighting is enabled or not. True means customized weighting enabled. When is_pack_sell equals to true, add_unit, add_weight and base_unit must be filled in. For example, base_unit equals to 5, add_unit equals to 2 and add_weight equals to 1.2. It means that Basic shipping cost will cover the first 5 pieces, freight calculating of which will base on a single product. For every additional 2 pieces, the shipping cost will be added to the total shipping cost for 1.2kg |
| `result.lot_num` | Number | no | Number of piece(s) in each pack. In case of packing sale,lotNum>1, and in case of unpacking sale, lotNum=1. |
| `result.mobile_detail` | String | no | mobile detail |
| `result.owner_member_id` | String | no | Out of date, please ignore |
| `result.owner_member_seq` | Number | no | Out of date, please ignore. |
| `result.package_height` | Number | no | package height |
| `result.package_length` | Number | no | package length |
| `result.package_width` | Number | no | package width |
| `result.product_id` | Number | no | product ID |
| `result.product_price` | String | no | Price for product |
| `result.product_status_type` | String | no | product status type |
| `result.product_unit` | Number | no | Product unit |
| `result.promise_template_id` | Number | no | Service template ID which the product is associated with |
| `result.reduce_strategy` | String | no | Stock reduction strategy. It is divided into 2 types: stock reduction after placing order (place_order_withhold) or stock reduction after payment (payment_success_deduct). |
| `result.sizechart_id` | Number | no | Size chart template ID that the product is associated with. |
| `result.subject` | String | no | Deprecated, please use multi_language_subject_list |
| `result.ws_offline_date` | String | no | The offline date of the product |
| `result.package_type` | Boolean | no | Packing sale: true; Unpacking sale: false. |
| `result.multi_language_subject_list` | Object[] | no | multi language subject list |
| `result.multi_language_subject_list.locale` | String | no | locale of the subject |
| `result.multi_language_subject_list.subject` | String | no | subject |
| `result.multi_language_description_list` | Object[] | no | multo language description list |
| `result.multi_language_description_list.locale` | String | no | locale of the descripiton |
| `result.multi_language_description_list.mobile_detail` | String | no | mobile detail |
| `result.multi_language_description_list.web_detail` | String | no | web detail |
| `result.multi_country_price_configuration` | Object | no | multi country price configuration |
| `result.multi_country_price_configuration.price_type` | String | no | price type |
| `result.multi_country_price_configuration.country_price_list` | Object[] | no | Price list for different countries |
| `result.multi_country_price_configuration.country_price_list.ship_to_country` | String | no | ship to country |
| `result.multi_country_price_configuration.country_price_list.sku_price_by_country_list` | Object[] | no | Sku price list under the same ship_to_country |
| `result.multi_country_price_configuration.country_price_list.sku_price_by_country_list.sku_code` | String | no | sku code |
| `result.multi_country_price_configuration.country_price_list.sku_price_by_country_list.price` | String | no | price |
| `result.multi_country_price_configuration.country_price_list.sku_price_by_country_list.discount_price` | String | no | discount price |
| `result.add_unit` | Number | no | Required when is_pack_sell equals to true. Value range for pieces to be added: 1-1000. Please refer to the field is_pack_sell for details. |
| `result.add_weight` | String | no | Required when is_pack_sell equals to true. It means weight to be correspondingly added. Range value: 0.001-500.000, reserving three decimal places and applying scale; Unit: kilogram(s). Please refer to the field is_pack_sell for details. |
| `result.aeop_a_e_multimedia` | Object | no | Multimedia information |
| `result.aeop_a_e_multimedia.aeop_a_e_videos` | Object[] | no | video information |
| `result.aeop_a_e_multimedia.aeop_a_e_videos.media_id` | Number | no | Video ID |
| `result.aeop_a_e_multimedia.aeop_a_e_videos.media_status` | String | no | The status of the video |
| `result.aeop_a_e_multimedia.aeop_a_e_videos.media_type` | String | no | The type of video |
| `result.aeop_a_e_multimedia.aeop_a_e_videos.poster_url` | String | no | URL of the video cover image |
| `result.aeop_a_e_multimedia.aeop_a_e_videos.ali_member_id` | Number | no | Seller admin ID |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.product.info.get' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051560238' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'product_id=1307422965' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.product.info.get')
request.add_api_param('product_id', '1307422965')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "result": {
    "gmt_create": "2018-12-03 15:17:33",
    "lot_num": "1",
    "mobile_detail": "balalaba",
    "subject": "English description",
    "multi_language_description_list": [
      {
        "mobile_detail": "{\"version\":\"2.0.0\",\"moduleList\":[{\"type\":\"html\",\"html\":{\"content\":\"Versión Global Xiaomi Redmi Note 5\"}}]}",
        "locale": "es_ES",
        "web_detail": "{\"version\":\"2.0.0\",\"moduleList\":[{\"type\":\"html\",\"html\":{\"content\":\"Versión Global Xiaomi Redmi Note 5\"}}]}"
      }
    ],
    "delivery_time": "60",
    "product_price": "10.23",
    "owner_member_seq": "1006680305",
    "package_type": "true",
    "base_unit": "2",
    "shipping_priority": "shippingPriority",
    "package_height": "30",
    "add_weight": "11.11",
    "store_delivery_type": "homeDelivery,storePickup",
    "image_u_r_ls": "http://g01.a.alicdn.com/kf/HTB13GKLJXXXXXbYaXXXq6xXFXXXi.jpg;http://g02.a.alicdn.com/kf/HTB1DkaWJXXXXXb6XFXXq6xXFXXXp.jpg;http://g02.a.alicdn.com/kf/HTB1pMCQJXXXXXcvXVXXq6xXFXXXm.jpg;http://g03.a.alicdn.com/kf/HTB1QhORJXXXXXbiXVXXq6xXFXXXx.jpg;http://g02.a.alicdn.com/kf/HTB1q1aLJXXXXXcfaXXXq6xXFXXXv.jpg",
    "product_id": "1234",
    "gross_weight": "40.12",
    "ws_offline_date": "2018-12-19 11:24:27",
    "promise_template_id": "100",
    "manufacturer_id": "20",
    "msr_eu_id": "20",
    "sizechart_id": "123",
    "aeop_a_e_multimedia": {
      "aeop_a_e_videos": [
        {
          "media_status": "approved",
          "media_type": "video",
          "media_id": "12345678",
          "poster_url": "http://img01.taobaocdn.com/bao/uploaded/TB1rNdGIVXXXXbTXFXXXXXXXXXX.jpg",
          "ali_member_id": "1006680305"
        }
      ]
    },
    "multi_language_subject_list": [
      {
        "subject": "Versión Global Xiaomi Redmi Note 5",
        "locale": "es_ES"
      }
    ],
    "product_unit": "100000015",
    "weight_unit": "1",
    "add_unit": "11",
    "detail": "\u003cdiv\u003e\u003c/div\u003e",
    "aeop_ae_product_propertys": [
      {
        "attr_name_id": "200000043",
        "attr_name": "size",
        "attr_value_id": "493",
        "attr_value_unit": "0",
        "attr_value": "2 - 5 kg"
      }
    ],
    "product_status_type": "onSelling",
    "gmt_modified": "2018-12-18 17:11:08",
    "currency_code": "USD",
    "is_pack_sell": "true",
    "aeop_ae_product_s_k_us": [
      {
        "sku_discount_price": "10.01",
        "sku_price": "200.07",
        "ipm_sku_stock": "1234",
        "sku_stock": "true",
        "active": "true",
        "id": "\"200000182:193;200007763:201336100\"",
        "ean_code": "12345678",
        "barcode": "0",
        "sku_code": "cfas00978",
        "currency_code": "USD",
        "aeop_sku_desc_property_list": [
          {
            "sku_property_value": "text value",
            "sku_property_name": "text",
            "property_value_id": "123",
            "sku_property_id": "123"
          }
        ],
        "aeop_s_k_u_property_list": [
          {
            "sku_property_value": "red",
            "sku_image": "http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg",
            "sku_property_name": "color",
            "sku_image_list": "[http://ae01.alicdn.com/kf/HTB19KVYX6LuK1Rjy0Fhq6xpdFXac.jpg]",
            "property_value_definition_name": "pink",
            "property_value_id": "366",
            "sku_property_id": "14"
          }
        ]
      }
    ],
    "category_id": "123456",
    "package_length": "10",
    "group_ids": [
      1002141,
      10024524
    ],
    "reduce_strategy": "place_order_withhold或payment_success_deduct",
    "multi_country_price_configuration": {
      "price_type": "absolute",
      "country_price_list": [
        {
          "sku_price_by_country_list": [
            {
              "price": "16",
              "discount_price": "12.99",
              "sku_code": "abc123"
            }
          ],
          "ship_to_country": "ES"
        }
      ]
    },
    "freight_template_id": "12345",
    "shipping_warehouse": "Poland",
    "product_manual": "a.pdf",
    "multi_country_main_images": [
      {
        "country_code": "ES",
        "main_image_urls": "xxx.link1.com;xxx.link2.com"
      }
    ],
    "bulk_order": "10",
    "owner_member_id": "aliqatest01",
    "item_qualifications": [
      {
        "type": "type",
        "value": "value",
        "key": "key"
      }
    ],
    "package_width": "20",
    "group_id": "10023",
    "bulk_discount": "90",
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
    }
  },
  "code": "0",
  "request_id": "0ba2887315178178017221014"
}
```
