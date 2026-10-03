# product info query for ds

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 11438

## Overview

product info query for ds

- **Last modified**: 2026-10-04 02:19:41
- **Views**: 500
- **Auth type**: 1
- **Path**: `aliexpress.ds.product.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ship_to_country` | String | yes | Country |
| `product_id` | Number | yes | Item ID |
| `target_currency` | String | no | Target currency |
| `target_language` | String | no | hi de ru pt ko in en it fr zh es iw ar vi th uk ja id pl he nl tr (lowercase) or "en_US"、"ko_KR"... |
| `remove_personal_benefit` | Boolean | no | if true, you will not get any crowd type promotion |
| `biz_model` | String | no | BETA version for open api business model |
| `province_code` | String | no | provice |
| `city_code` | String | no | city |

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
| `rsp_msg` | String | yes | result message |
| `rsp_code` | Number | yes | result code |
| `result` | Object | yes | Product search results |
| `result.ae_item_properties` | Object[] | yes | Attribute information |
| `result.ae_item_properties.attr_value_start` | String | yes | Interval attribute start value |
| `result.ae_item_properties.attr_value_id` | Number | yes | Attribute ID |
| `result.ae_item_properties.attr_value_end` | String | yes | End value of interval attribute |
| `result.ae_item_properties.attr_value` | String | yes | Attribute value |
| `result.ae_item_properties.attr_value_unit` | String | yes | Attribute unit |
| `result.ae_item_properties.attr_name` | String | yes | Attribute name |
| `result.ae_item_properties.attr_name_id` | Number | yes | Attribute ID |
| `result.ae_item_sku_info_dtos` | Object[] | yes | SKU information |
| `result.ae_item_sku_info_dtos.offer_bulk_sale_price` | String | yes | SKU bulk discount price |
| `result.ae_item_sku_info_dtos.sku_available_stock` | Number | yes | SKU inventory |
| `result.ae_item_sku_info_dtos.sku_bulk_order` | Number | yes | Minimum number of batches |
| `result.ae_item_sku_info_dtos.sku_price` | String | yes | Origin SKU price. Value range: 0.01-100000; Unit: USD. Such as: 200.07, which means: 200 US dollars 7 points. Need to be in the correct price range. |
| `result.ae_item_sku_info_dtos.offer_sale_price` | String | yes | SKU discount price |
| `result.ae_item_sku_info_dtos.id` | String | yes | sku attribute  unique key |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos` | Object[] | yes | SKU attribute object |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.sku_property_value` | String | yes | Attribute value |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.property_value_id` | Number | yes | Custom id |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.sku_property_name` | String | yes | Attribute name |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.sku_property_id` | Number | yes | Attribute ID |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.property_value_definition_name` | String | yes | Custom name |
| `result.ae_item_sku_info_dtos.ae_sku_property_dtos.sku_image` | String | yes | SKU pictures |
| `result.ae_item_sku_info_dtos.barcode` | String | yes | Commodity barcode |
| `result.ae_item_sku_info_dtos.currency_code` | String | yes | The currency unit of the product. U.S. Dollar: USD, Ruble: RUB |
| `result.ae_item_sku_info_dtos.sku_id` | String | no | sku id, can be used for aliexpress.logistics.buyer.freight.calculate request |
| `result.ae_item_sku_info_dtos.sku_attr` | String | no | sku attribute  unique key in new field name |
| `result.ae_item_sku_info_dtos.ean_code` | String | no | eanCode |
| `result.ae_item_sku_info_dtos.price_include_tax` | Boolean | no | if the price include tax |
| `result.ae_item_sku_info_dtos.wholesale_price_tiers` | Object[] | no | display when the item has wholesale price |
| `result.ae_item_sku_info_dtos.wholesale_price_tiers.min_quantity` | String | no | threshold quantity for wholesale |
| `result.ae_item_sku_info_dtos.wholesale_price_tiers.discount` | String | no | discount rate |
| `result.ae_item_sku_info_dtos.wholesale_price_tiers.wholesale_price` | String | no | whole price |
| `result.ae_item_sku_info_dtos.buy_amount_limit_set_by_promotion` | String | no | promotion buy limit |
| `result.ae_item_sku_info_dtos.limit_strategy` | String | no | the limit strategy after you reach promotion limit |
| `result.ae_item_sku_info_dtos.tax_currency_code` | String | no | currency code of tax |
| `result.ae_item_sku_info_dtos.tax_amount` | String | no | tax amount |
| `result.ae_item_sku_info_dtos.estimated_import_charges` | String | no | Products from the People's Republic of China (which include products from Hong Kong) entering the U.S. for consumption will be subject to all applicable import charges (duties, taxes, fees, exactions, etc.) according to the currently effective regulatory requirements in the U.S. To ensure compliance with such requriements, these applicable import charges may be remitted to U.S. regulatory authorities on your behalf. |
| `result.ae_item_sku_info_dtos.channel_discount_price` | String | no | ds channel price |
| `result.ae_item_sku_info_dtos.sl_related_skuId` | Number | no | super link skuId |
| `result.ae_multimedia_info_dto` | Object | yes | Multimedia information |
| `result.ae_multimedia_info_dto.ae_video_dtos` | Object[] | yes | Video information |
| `result.ae_multimedia_info_dto.ae_video_dtos.poster_url` | String | yes | The URL of the video cover image |
| `result.ae_multimedia_info_dto.ae_video_dtos.media_status` | String | yes | Video status |
| `result.ae_multimedia_info_dto.ae_video_dtos.ali_member_id` | Number | yes | Seller's master account ID |
| `result.ae_multimedia_info_dto.ae_video_dtos.media_type` | String | yes | Type of video |
| `result.ae_multimedia_info_dto.ae_video_dtos.media_id` | Number | yes | Video ID |
| `result.ae_multimedia_info_dto.ae_video_dtos.media_url` | String | no | media url |
| `result.ae_multimedia_info_dto.image_urls` | String | yes | List of main images of the product |
| `result.package_info_dto` | Object | yes | Package information |
| `result.package_info_dto.base_unit` | Number | yes | Number of basic products for custom weighing |
| `result.package_info_dto.package_height` | Number | yes | Product height |
| `result.package_info_dto.gross_weight` | String | yes | The gross weight of the product |
| `result.package_info_dto.package_length` | Number | yes | The length of the product |
| `result.package_info_dto.package_width` | Number | yes | Product width |
| `result.package_info_dto.product_unit` | Number | yes | Unit of commodity |
| `result.package_info_dto.package_type` | Boolean | yes | Type of packaging |
| `result.ae_store_info` | Object | yes | Store Information |
| `result.ae_store_info.item_as_described_rating` | String | yes | Product description, 1-5 stars |
| `result.ae_store_info.communication_rating` | String | yes | Seller service, 1-5 stars |
| `result.ae_store_info.shipping_speed_rating` | String | yes | Logistics, 1-5 stars |
| `result.ae_store_info.store_name` | String | yes | Shop name |
| `result.ae_store_info.store_id` | Number | yes | Store ID |
| `result.ae_store_info.store_country_code` | String | no | store country code, can be used as 'ship from' country of the sku |
| `result.product_id_converter_result` | Object | no | product id converter result |
| `result.product_id_converter_result.main_product_id` | Number | no | main productId |
| `result.product_id_converter_result.sub_product_id` | Object | no | sub productId |
| `result.has_whole_sale` | Boolean | no | has wholesale price |
| `result.manufacturer_info` | Object | no | manufacturer info |
| `result.manufacturer_info.name` | String | no | name |
| `result.manufacturer_info.address` | String | no | address |
| `result.manufacturer_info.email` | String | no | email |
| `result.manufacturer_info.country_name` | String | no | country_name |
| `result.manufacturer_info.phone_prefix` | String | no | phone_prefix |
| `result.manufacturer_info.phone` | String | no | phone |
| `result.logistics_info_dto` | Object | yes | Logistics information |
| `result.logistics_info_dto.ship_to_country` | String | yes | Country |
| `result.logistics_info_dto.delivery_time` | Number | yes | Goods lead time |
| `result.ae_item_base_info_dto` | Object | yes | Basic commodity information |
| `result.ae_item_base_info_dto.evaluation_count` | String | yes | Evaluation number |
| `result.ae_item_base_info_dto.owner_member_seq_long` | Number | yes | Seller's master account ID |
| `result.ae_item_base_info_dto.detail` | String | yes | Commodity detailed description |
| `result.ae_item_base_info_dto.currency_code` | String | yes | The currency unit of the commodity. U.S. Dollar: USD, Ruble: RUB |
| `result.ae_item_base_info_dto.category_id` | Number | yes | ID of the category of the product |
| `result.ae_item_base_info_dto.sales_count` | String | no | Sales volume of product |
| `result.ae_item_base_info_dto.category_sequence` | String | no | category sequence |
| `result.ae_item_base_info_dto.separated_listing` | Boolean | no | is separated per sku |
| `result.ae_item_base_info_dto.sl_product` | Boolean | no | is super link product |
| `result.ae_item_base_info_dto.sl_related_product_id` | Number | no | super link product id |
| `result.ae_item_base_info_dto.gmt_modified` | String | yes | Item Updated Time |
| `result.ae_item_base_info_dto.product_id` | Number | yes | Item ID |
| `result.ae_item_base_info_dto.subject` | String | yes | The title of the product |
| `result.ae_item_base_info_dto.product_status_type` | String | yes | Product status |
| `result.ae_item_base_info_dto.gmt_create` | String | yes | Commodity creation time |
| `result.ae_item_base_info_dto.mobile_detail` | String | yes | Mobile detailed description |
| `result.ae_item_base_info_dto.avg_evaluation_rating` | String | yes | Average rating stars, 1-5 stars |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.product.get' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051581111' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'ship_to_country=US' \
-d 'product_id=1005003784285827' \
-d 'target_currency=USD' \
-d 'target_language=en' \
-d 'remove_personal_benefit=false' \
-d 'biz_model=biz_model' \
-d 'province_code=provice' \
-d 'city_code=city' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.product.get')
request.add_api_param('ship_to_country', 'US')
request.add_api_param('product_id', '1005003784285827')
request.add_api_param('target_currency', 'USD')
request.add_api_param('target_language', 'en')
request.add_api_param('remove_personal_benefit', 'false')
request.add_api_param('biz_model', 'biz_model')
request.add_api_param('province_code', 'provice')
request.add_api_param('city_code', 'city')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "result": {
    "ae_item_sku_info_dtos": [
      {
        "tax_amount": "652",
        "sku_attr": "73:175#Black Green;71:193#Polarized",
        "offer_sale_price": "3.94",
        "estimated_import_charges": "24.85",
        "sku_id": "12000027158136202",
        "wholesale_price_tiers": [
          {
            "min_quantity": "1",
            "wholesale_price": "\"5.78\"",
            "discount": "0.52"
          }
        ],
        "ean_code": "eanCode",
        "limit_strategy": "create_order_fail",
        "price_include_tax": "true",
        "currency_code": "USD",
        "sl_related_skuId": "12222",
        "sku_price": "3.94",
        "buy_amount_limit_set_by_promotion": "3",
        "offer_bulk_sale_price": "3.74",
        "sku_available_stock": "57",
        "id": "73:175#Black Green;71:193#Polarized",
        "sku_bulk_order": "10",
        "tax_currency_code": "USD",
        "barcode": "320325455",
        "channel_discount_price": "2.99",
        "ae_sku_property_dtos": [
          {
            "sku_property_value": "green",
            "sku_image": "https://ae04.alicdn.com/kf/Hba46f8222fdf4440a271134f8ce2ca2aB.jpg",
            "sku_property_name": "Lenses Color",
            "property_value_definition_name": "Black Green",
            "property_value_id": "175",
            "sku_property_id": "73"
          }
        ]
      }
    ],
    "ae_multimedia_info_dto": {
      "ae_video_dtos": [
        {
          "media_status": "approved",
          "media_type": "MAIN_IMAGE_VIDEO",
          "poster_url": "https://img.alicdn.com/imgextra/i4/6000000004252/O1CN01R1TCD21hHSjEOLpKT_!!6000000004252-0-tbvideo.jpg",
          "ali_member_id": "227887939",
          "media_id": "296195919792",
          "media_url": "media url"
        }
      ],
      "image_urls": "https://ae04.alicdn.com/kf/H551494696f2342edbeee5d2f288f4d1cv.jpg;https://ae04.alicdn.com/kf/H847c9c1b04614adfa20f042cc4490df6S.jpg;https://ae04.alicdn.com/kf/H1936d341e4bf4773ace153b527070a07C.jpg;https://ae04.alicdn.com/kf/Hf0cc14d4cc5741dc91b6dcf90bf5553cu.jpg;https://ae04.alicdn.com/kf/H80cb5bc712984795a850e9fc3a156d9fV.jpg;https://ae04.alicdn.com/kf/H71d81f9898af4d72b3bd18f7fffeb557j.jpg"
    },
    "package_info_dto": {
      "package_width": "8",
      "package_height": "6",
      "package_length": "18",
      "gross_weight": "0.050",
      "package_type": "false",
      "product_unit": "100000015",
      "base_unit": "2"
    },
    "product_id_converter_result": {
      "main_product_id": "32982857990",
      "sub_product_id": {
        "US": 2251832796543238
      }
    },
    "logistics_info_dto": {
      "delivery_time": "5",
      "ship_to_country": "CA"
    },
    "ae_item_base_info_dto": {
      "gmt_create": "0",
      "mobile_detail": "\u003cdiv\u003eThis is a product\u003c/div\u003e",
      "category_sequence": "(Beta Release) Only open to whitelist appkey",
      "subject": "FUQIAN 2022 Fashion Square Polarized Sunglasses Men Vintage Plastic Male Sun Glasses Women Stylish Black Sport Shades UV400",
      "evaluation_count": "1004",
      "sales_count": "1000+",
      "sl_related_product_id": "12234444",
      "product_status_type": "onSelling",
      "avg_evaluation_rating": "4.8",
      "separated_listing": "false",
      "gmt_modified": "0",
      "currency_code": "CNY",
      "sl_product": "false",
      "owner_member_seq_long": "227887939",
      "category_id": "33902",
      "product_id": "4000903675543",
      "detail": "\u003cdiv\u003eThis is a product\u003c/div\u003e"
    },
    "manufacturer_info": {
      "address": "address",
      "phone": "phone",
      "name": "name",
      "country_name": "China",
      "email": "email",
      "phone_prefix": "86"
    },
    "has_whole_sale": "true",
    "ae_item_properties": [
      {
        "attr_name_id": "2",
        "attr_value_id": "110567917",
        "attr_value_unit": "piece",
        "attr_name": "Brand Name",
        "attr_value_start": "1",
        "attr_value_end": "10",
        "attr_value": "FUQIAN"
      }
    ],
    "ae_store_info": {
      "store_id": "4874072",
      "shipping_speed_rating": "4.7",
      "communication_rating": "4.7",
      "store_name": "FUQIAN Eyewear Store",
      "store_country_code": "CN",
      "item_as_described_rating": "4.7"
    }
  },
  "code": "0",
  "rsp_code": "200",
  "rsp_msg": "Call succeeds",
  "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `Item is not allowed to this country` | Item is not allowed to this country | The product is prohibited from sale in this country. Please change the country or product. |
| `ITEM_ID_NOT_FOUND` | ITEM_ID_NOT_FOUND | The product itemid is wrong, please check the itemid |
| `System Error` | System Error | System error,Need to contact technical support |
