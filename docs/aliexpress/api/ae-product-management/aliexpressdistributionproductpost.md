# DistributionPublishForAEChannel

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1780

## Overview

The supply of goods is distributed to the AE channel through the Huotong platform.

- **Last modified**: 2025-02-13 11:38:17
- **Views**: 1505
- **Auth type**: 2
- **Path**: `aliexpress.distribution.product.post`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `post_product_request` | Object | yes | input param |
| `post_product_request.src_product_id` | String | yes | Source Product Id |
| `post_product_request.model_no` | String | yes | Product Model Number |
| `post_product_request.multi_language_description_list` | Object[] | no | Product Description including pc and mobile |
| `post_product_request.multi_language_description_list.language` | String | no | Language |
| `post_product_request.multi_language_description_list.web_detail` | String | no | Product Description Html |
| `post_product_request.multi_language_description_list.mobile_detail` | Object | no | Product Mobile Description |
| `post_product_request.multi_language_description_list.mobile_detail.version` | String | no | Version of Product Mobile Description |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList` | Object[] | no | Description Module List |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.type` | String | no | Module Type |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.texts` | Object[] | no | Text Module List |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.texts.content` | String | no | Text Module Content |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.texts.class_type` | String | no | Text Module Class Type |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.images` | Object[] | no | Image Module List |
| `post_product_request.multi_language_description_list.mobile_detail.moduleList.images.url` | String | no | Image Url |
| `post_product_request.multi_language_subject_list` | Object[] | yes | Product Title in multi-language |
| `post_product_request.multi_language_subject_list.language` | String | yes | Product Title Language |
| `post_product_request.multi_language_subject_list.subject` | String | yes | Product Title Content |
| `post_product_request.size_chart_image_list` | Object[] | no | Size Chart Image in multi-language |
| `post_product_request.size_chart_image_list.language` | String | no | Size Chart Image Language |
| `post_product_request.size_chart_image_list.subject` | String | no | Size Chart Image Url |
| `post_product_request.package_length` | String | no | Unit in cm |
| `post_product_request.package_width` | String | no | Unit in cm |
| `post_product_request.package_height` | String | no | Unit in cm |
| `post_product_request.weight` | String | no | Unit in kg |
| `post_product_request.category_id` | String | yes | Source Category Id |
| `post_product_request.brand_name` | String | no | Source Brand Name |
| `post_product_request.brand_id` | String | yes | Source Brand Id |
| `post_product_request.language` | String | yes | Language |
| `post_product_request.site_code` | String | yes | Source Site Code |
| `post_product_request.attribute_list` | Object[] | yes | Product Non Sale Attribute List |
| `post_product_request.attribute_list.attribute_name` | String | yes | Product Attribute Name |
| `post_product_request.attribute_list.attribute_name_id` | String | yes | Product Attribute Name ID |
| `post_product_request.attribute_list.attribute_value` | String | yes | Product Attribute Value |
| `post_product_request.attribute_list.attribute_value_id` | String | yes | Product Attribute Value ID |
| `post_product_request.main_image_urls_list` | String[] | yes | Product Main Image List |
| `post_product_request.sku_info_list` | Object[] | yes | Product SKU List |
| `post_product_request.sku_info_list.price` | String | yes | SKU Price |
| `post_product_request.sku_info_list.bar_code` | String | yes | SKU BarCode |
| `post_product_request.sku_info_list.ean_code` | String | yes | SKU EanCode |
| `post_product_request.sku_info_list.inventory` | String | yes | SKU Inventory |
| `post_product_request.sku_info_list.sku_code` | String | yes | SKU Code |
| `post_product_request.sku_info_list.sku_attributes_list` | Object[] | yes | SKU Sale Attribute List |
| `post_product_request.sku_info_list.sku_attributes_list.sku_image_url` | String | no | SKU Image Url |
| `post_product_request.sku_info_list.sku_attributes_list.sku_attribute_name` | String | yes | SKU Attribute Name |
| `post_product_request.sku_info_list.sku_attributes_list.sku_attribute_name_id` | String | yes | SKU Attribute Name ID |
| `post_product_request.sku_info_list.sku_attributes_list.sku_attribute_value` | String | yes | SKU Attribute Value |
| `post_product_request.sku_info_list.sku_attributes_list.sku_attribute_value_id` | String | yes | SKU Attribute Value ID |
| `post_product_request.sku_info_list.inventory_type` | String | no | Warehouse Type |
| `post_product_request.extra_params` | String | no | Extra Params In Json String |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `data` | Number | no | When invoked successfully, Aliexpress will return the src product id |
| `errorCode` | String | no | Error Code |
| `errorMessage` | String | no | Error Message |
| `success` | String | no | Is the biz success |
| `traceId` | String | no | Internal Trace  |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.distribution.product.post' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051559029' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'post_product_request=%7B%22extra_params%22%3A%22%7B%7D%22%2C%22main_image_urls_list%22%3A%5B%22%5B%5D%22%2C%22%5B%5D%22%5D%2C%22sku_info_list%22%3A%5B%7B%22price%22%3A%2296.99%22%2C%22bar_code%22%3A%22K01820000392%22%2C%22sku_attributes_list%22%3A%5B%7B%22sku_attribute_value%22%3A%22color-attribute-name%28Color%29%22%2C%22sku_attribute_name%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22sku_image_url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22sku_attribute_name_id%22%3A%22name-1%2847%29%22%2C%22sku_attribute_value_id%22%3A%22id%280%29%22%7D%2C%7B%22sku_attribute_value%22%3A%22color-attribute-name%28Color%29%22%2C%22sku_attribute_name%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22sku_image_url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22sku_attribute_name_id%22%3A%22name-1%2847%29%22%2C%22sku_attribute_value_id%22%3A%22id%280%29%22%7D%5D%2C%22ean_code%22%3A%22K01820000392%22%2C%22inventory_type%22%3A%22Seller+warehouse%22%2C%22inventory%22%3A%2220%22%2C%22sku_code%22%3A%22893592549%22%7D%2C%7B%22price%22%3A%2296.99%22%2C%22bar_code%22%3A%22K01820000392%22%2C%22sku_attributes_list%22%3A%5B%7B%22sku_attribute_value%22%3A%22color-attribute-name%28Color%29%22%2C%22sku_attribute_name%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22sku_image_url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22sku_attribute_name_id%22%3A%22name-1%2847%29%22%2C%22sku_attribute_value_id%22%3A%22id%280%29%22%7D%2C%7B%22sku_attribute_value%22%3A%22color-attribute-name%28Color%29%22%2C%22sku_attribute_name%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22sku_image_url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22sku_attribute_name_id%22%3A%22name-1%2847%29%22%2C%22sku_attribute_value_id%22%3A%22id%280%29%22%7D%5D%2C%22ean_code%22%3A%22K01820000392%22%2C%22inventory_type%22%3A%22Seller+warehouse%22%2C%22inventory%22%3A%2220%22%2C%22sku_code%22%3A%22893592549%22%7D%5D%2C%22multi_language_description_list%22%3A%5B%7B%22mobile_detail%22%3A%7B%22moduleList%22%3A%5B%7B%22images%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%5D%2C%22texts%22%3A%5B%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%2C%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%5D%2C%22type%22%3A%22text-image%22%7D%2C%7B%22images%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%5D%2C%22texts%22%3A%5B%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%2C%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%5D%2C%22type%22%3A%22text-image%22%7D%5D%2C%22version%22%3A%222.0.0%22%7D%2C%22language%22%3A%22en%22%2C%22web_detail%22%3A%22%5C%22%5C%22%22%7D%2C%7B%22mobile_detail%22%3A%7B%22moduleList%22%3A%5B%7B%22images%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%5D%2C%22texts%22%3A%5B%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%2C%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%5D%2C%22type%22%3A%22text-image%22%7D%2C%7B%22images%22%3A%5B%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%2C%7B%22url%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty1362%2Fproduct%2Fmedia%2Fimages%2Fprod%2FQC%2F20240613%2F13%2Fd486494e-2d6b-3761-bcba-d0a4815d29b2%2F1_org_zoom.jpg%22%7D%5D%2C%22texts%22%3A%5B%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%2C%7B%22class_type%22%3A%22body%22%2C%22content%22%3A%224.5+CM+Goods+Type%3A+Artificial+Leather%22%7D%5D%2C%22type%22%3A%22text-image%22%7D%5D%2C%22version%22%3A%222.0.0%22%7D%2C%22language%22%3A%22en%22%2C%22web_detail%22%3A%22%5C%22%5C%22%22%7D%5D%2C%22multi_language_subject_list%22%3A%5B%7B%22subject%22%3A%22Bambi+Women%E2%80%98s+Sneakers%22%2C%22language%22%3A%22en%22%7D%2C%7B%22subject%22%3A%22Bambi+Women%E2%80%98s+Sneakers%22%2C%22language%22%3A%22en%22%7D%5D%2C%22weight%22%3A%220.4%22%2C%22brand_name%22%3A%22Bambi%22%2C%22language%22%3A%22en%22%2C%22size_chart_image_list%22%3A%5B%7B%22subject%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22language%22%3A%22en%22%7D%2C%7B%22subject%22%3A%22https%3A%2F%2Fcdn.dsmcdn.com%2Fty517%2Fproduct%2Fmedia%2Fimages%2F20220824%2F14%2F165032750%2F482058333%2F4%2F4_org_zoom.jpg%22%2C%22language%22%3A%22en%22%7D%5D%2C%22site_code%22%3A%22DE%22%2C%22model_no%22%3A%22TWOSS22EL00791%22%2C%22src_product_id%22%3A%22121212%22%2C%22brand_id%22%3A%221123%22%2C%22package_width%22%3A%2220%22%2C%22package_height%22%3A%2236%22%2C%22category_id%22%3A%22975%22%2C%22attribute_list%22%3A%5B%7B%22attribute_name%22%3A%22color-attribute-name%28Color%29%22%2C%22attribute_value%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22attribute_value_id%22%3A%22id%280%29%22%2C%22attribute_name_id%22%3A%22name-1%2847%29%22%7D%2C%7B%22attribute_name%22%3A%22color-attribute-name%28Color%29%22%2C%22attribute_value%22%3A%22color-name%28Wei%C3%9F%29%22%2C%22attribute_value_id%22%3A%22id%280%29%22%2C%22attribute_name_id%22%3A%22name-1%2847%29%22%7D%5D%2C%22package_length%22%3A%2212%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.distribution.product.post')
request.add_api_param('post_product_request', '{\\"extra_params\\":\\"{}\\",\\"main_image_urls_list\\":[\\"[]\\",\\"[]\\"],\\"sku_info_list\\":[{\\"price\\":\\"96.99\\",\\"bar_code\\":\\"K01820000392\\",\\"sku_attributes_list\\":[{\\"sku_attribute_value\\":\\"color-attribute-name(Color)\\",\\"sku_attribute_name\\":\\"color-name(Wei\ß)\\",\\"sku_image_url\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"sku_attribute_name_id\\":\\"name-1(47)\\",\\"sku_attribute_value_id\\":\\"id(0)\\"},{\\"sku_attribute_value\\":\\"color-attribute-name(Color)\\",\\"sku_attribute_name\\":\\"color-name(Wei\ß)\\",\\"sku_image_url\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"sku_attribute_name_id\\":\\"name-1(47)\\",\\"sku_attribute_value_id\\":\\"id(0)\\"}],\\"ean_code\\":\\"K01820000392\\",\\"inventory_type\\":\\"Seller warehouse\\",\\"inventory\\":\\"20\\",\\"sku_code\\":\\"893592549\\"},{\\"price\\":\\"96.99\\",\\"bar_code\\":\\"K01820000392\\",\\"sku_attributes_list\\":[{\\"sku_attribute_value\\":\\"color-attribute-name(Color)\\",\\"sku_attribute_name\\":\\"color-name(Wei\ß)\\",\\"sku_image_url\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"sku_attribute_name_id\\":\\"name-1(47)\\",\\"sku_attribute_value_id\\":\\"id(0)\\"},{\\"sku_attribute_value\\":\\"color-attribute-name(Color)\\",\\"sku_attribute_name\\":\\"color-name(Wei\ß)\\",\\"sku_image_url\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"sku_attribute_name_id\\":\\"name-1(47)\\",\\"sku_attribute_value_id\\":\\"id(0)\\"}],\\"ean_code\\":\\"K01820000392\\",\\"inventory_type\\":\\"Seller warehouse\\",\\"inventory\\":\\"20\\",\\"sku_code\\":\\"893592549\\"}],\\"multi_language_description_list\\":[{\\"mobile_detail\\":{\\"moduleList\\":[{\\"images\\":[{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"},{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"}],\\"texts\\":[{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"},{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"}],\\"type\\":\\"text-image\\"},{\\"images\\":[{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"},{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"}],\\"texts\\":[{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"},{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"}],\\"type\\":\\"text-image\\"}],\\"version\\":\\"2.0.0\\"},\\"language\\":\\"en\\",\\"web_detail\\":\\"\\\\\\"\\\\\\"\\"},{\\"mobile_detail\\":{\\"moduleList\\":[{\\"images\\":[{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"},{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"}],\\"texts\\":[{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"},{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"}],\\"type\\":\\"text-image\\"},{\\"images\\":[{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"},{\\"url\\":\\"https://cdn.dsmcdn.com/ty1362/product/media/images/prod/QC/20240613/13/d486494e-2d6b-3761-bcba-d0a4815d29b2/1_org_zoom.jpg\\"}],\\"texts\\":[{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"},{\\"class_type\\":\\"body\\",\\"content\\":\\"4.5 CM Goods Type: Artificial Leather\\"}],\\"type\\":\\"text-image\\"}],\\"version\\":\\"2.0.0\\"},\\"language\\":\\"en\\",\\"web_detail\\":\\"\\\\\\"\\\\\\"\\"}],\\"multi_language_subject_list\\":[{\\"subject\\":\\"Bambi Women\‘s Sneakers\\",\\"language\\":\\"en\\"},{\\"subject\\":\\"Bambi Women\‘s Sneakers\\",\\"language\\":\\"en\\"}],\\"weight\\":\\"0.4\\",\\"brand_name\\":\\"Bambi\\",\\"language\\":\\"en\\",\\"size_chart_image_list\\":[{\\"subject\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"language\\":\\"en\\"},{\\"subject\\":\\"https://cdn.dsmcdn.com/ty517/product/media/images/20220824/14/165032750/482058333/4/4_org_zoom.jpg\\",\\"language\\":\\"en\\"}],\\"site_code\\":\\"DE\\",\\"model_no\\":\\"TWOSS22EL00791\\",\\"src_product_id\\":\\"121212\\",\\"brand_id\\":\\"1123\\",\\"package_width\\":\\"20\\",\\"package_height\\":\\"36\\",\\"category_id\\":\\"975\\",\\"attribute_list\\":[{\\"attribute_name\\":\\"color-attribute-name(Color)\\",\\"attribute_value\\":\\"color-name(Wei\ß)\\",\\"attribute_value_id\\":\\"id(0)\\",\\"attribute_name_id\\":\\"name-1(47)\\"},{\\"attribute_name\\":\\"color-attribute-name(Color)\\",\\"attribute_value\\":\\"color-name(Wei\ß)\\",\\"attribute_value_id\\":\\"id(0)\\",\\"attribute_name_id\\":\\"name-1(47)\\"}],\\"package_length\\":\\"12\\"}')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "traceId": "2101646317236046741925491d1212",
 "code": "0",
 "data": "1615652",
 "success": "true",
 "errorMessage": "Please modify your request based on the following error message.",
 "errorCode": "S00-10-10000-001",
 "request_id": "0ba2887315178178017221014"
}
```
