# get hotproducts

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 700

## Overview

get hotproducts

- **Last modified**: 2022-04-07 16:14:13
- **Views**: 20000
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.hotproduct.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_signature` | String | no | API signature |
| `category_ids` | String | no | List of category ID, you can get category ID via "get category" API https://developers.aliexpress.com/en/doc.htm?docId=45801&docType=2 |
| `fields` | String | no | Respond parameter list, eg: commission_rate,sale_price |
| `keywords` | String | no | Filter products by keywords. eg: mp3 |
| `max_sale_price` | Number | no | Filter products by highest price, unit cent |
| `min_sale_price` | Number | no | Filter products by lowest price, unit cent |
| `page_no` | Number | no | Page number |
| `page_size` | Number | no | Record count of each page, 1 - 50 |
| `platform_product_type` | String | no | product type：ALL,PLAZA,TMALL |
| `sort` | String | no | sort by:SALE_PRICE_ASC, SALE_PRICE_DESC, LAST_VOLUME_ASC, LAST_VOLUME_DESC |
| `target_currency` | String | no | target currency:USD, GBP, CAD, EUR, UAH, MXN, TRY, RUB, BRL, AUD, INR, JPY, IDR, SEK,KRW |
| `target_language` | String | no | target language:EN,RU,PT,ES,FR,ID,IT,TH,JA,AR,VI,TR,DE,HE,KO,NL,PL,MX,CL,IW,IN |
| `tracking_id` | String | no | Your trackingID |
| `delivery_days` | String | no | Estimated delivery days. 3：in 3 days，5：in 5 days，7：in 7 days，10：in 10 days |
| `ship_to_country` | String | no | The Ship to country. Filter products that can be sent to that country; Returns the price according to the country’s tax rate policy. |
| `promotion_name` | String | no | Promotion name, you can get Promotion name via "get featuredpromo info" API. |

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
| `resp_result` | Object | no | Respond result |
| `resp_result.resp_code` | Number | no | Respond status code |
| `resp_result.resp_msg` | String | no | Description of the respond status code |
| `resp_result.result` | Object | no | Detail of the respond |
| `resp_result.result.current_page_no` | Number | no | Current respond page |
| `resp_result.result.current_record_count` | Number | no | Current respond amount |
| `resp_result.result.products` | Object[] | no | Respond product amount |
| `resp_result.result.products.sku_id` | Number | no | SKU ID |
| `resp_result.result.products.tax_rate` | String | no | Product tax rate, required when querying delivery. |
| `resp_result.result.products.app_sale_price` | String | no | sale price on App |
| `resp_result.result.products.app_sale_price_currency` | String | no | currency of sale price on App |
| `resp_result.result.products.commission_rate` | String | no | Commission rate is applicable to non-relevant market countries and non hot product promolinks. For relevant market countries commission please use relevant_market_commission_rate; For hot product promolinks please use hot_product_commission. |
| `resp_result.result.products.discount` | String | no | Discount rate |
| `resp_result.result.products.evaluate_rate` | String | no | product Evaluate rate |
| `resp_result.result.products.first_level_category_id` | Number | no | First level category ID |
| `resp_result.result.products.first_level_category_name` | String | no | First level category name |
| `resp_result.result.products.lastest_volume` | Number | no | Sales volume in the last 30 days |
| `resp_result.result.products.hot_product_commission_rate` | String | no | Hot product commission rate |
| `resp_result.result.products.original_price` | String | no | Original price of product |
| `resp_result.result.products.original_price_currency` | String | no | currency of original price |
| `resp_result.result.products.platform_product_type` | String | no | product Type：ALL, PLAZA,TMALL |
| `resp_result.result.products.product_detail_url` | String | no | url link of Product detail, not promotion link |
| `resp_result.result.products.product_id` | Number | no | Product ID |
| `resp_result.result.products.product_main_image_url` | String | no | Main image url of product |
| `resp_result.result.products.product_small_image_urls` | String[] | no | Small image url list of product |
| `resp_result.result.products.product_title` | String | no | Product title |
| `resp_result.result.products.product_video_url` | String | no | Video url of product |
| `resp_result.result.products.promotion_link` | String | no | Promotion link of product |
| `resp_result.result.products.sale_price` | String | no | Sale price (Non-APP Sale price) |
| `resp_result.result.products.sale_price_currency` | String | no | currency of Sale price |
| `resp_result.result.products.second_level_category_id` | Number | no | Second level category ID |
| `resp_result.result.products.second_level_category_name` | String | no | Second level category Name |
| `resp_result.result.products.shop_name` | String | no | Shop name of product |
| `resp_result.result.products.shop_id` | Number | no | Shop id of product |
| `resp_result.result.products.shop_url` | String | no | Shop url of product |
| `resp_result.result.products.target_app_sale_price` | String | no | sale price on App in target currency |
| `resp_result.result.products.target_app_sale_price_currency` | String | no | target currency of sale price on App |
| `resp_result.result.products.target_original_price` | String | no | Original price in target currency |
| `resp_result.result.products.target_original_price_currency` | String | no | target currency of Original price |
| `resp_result.result.products.target_sale_price` | String | no | Non-App sale price in target currency |
| `resp_result.result.products.target_sale_price_currency` | String | no | currency of target Non-App sale price |
| `resp_result.result.products.relevant_market_commission_rate` | String | no | commission rate for relevant market(only for relevant market countries: RU, AM, AZ, BY, GE, KG, KZ, MD, TJ, TM, UZ) |
| `resp_result.result.products.promo_code_info` | Object | no | code |
| `resp_result.result.products.promo_code_info.promo_code` | String | no | promotion code |
| `resp_result.result.products.promo_code_info.code_campaigntype` | String | no | campaigntype of promotion 0 means get X$ off from XX, 1 means get X% off from XX. |
| `resp_result.result.products.promo_code_info.code_value` | String | no | value of promotion |
| `resp_result.result.products.promo_code_info.code_availabletime_start` | String | no | Start time of expiry date, PST time |
| `resp_result.result.products.promo_code_info.code_availabletime_end` | String | no | End time of expiry date, PST time |
| `resp_result.result.products.promo_code_info.code_mini_spend` | String | no | code minimum threshold 0 means unlimited |
| `resp_result.result.products.promo_code_info.code_quantity` | String | no | code remaining usable quantity |
| `resp_result.result.products.promo_code_info.code_promotionurl` | String | no | product&code in one promotion url |
| `resp_result.result.products.ship_to_days` | String | no | Ship-to country and estimated delivery days. |
| `resp_result.result.total_page_no` | Number | no | total page number |
| `resp_result.result.total_record_count` | Number | no | total record count |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.hotproduct.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051535190' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'app_signature=sssfffxxgggg' \\
-d 'category_ids=111%2C222%2C333' \\
-d 'fields=app_sale_price%2Cshop_id' \\
-d 'keywords=mp3' \\
-d 'max_sale_price=33333' \\
-d 'min_sale_price=22222' \\
-d 'page_no=111' \\
-d 'page_size=50' \\
-d 'platform_product_type=ALL' \\
-d 'sort=SALE_PRICE_ASC' \\
-d 'target_currency=USD' \\
-d 'target_language=EN' \\
-d 'tracking_id=trackingId' \\
-d 'delivery_days=3' \\
-d 'ship_to_country=US' \\
-d 'promotion_name=Business+Top+Sellers+with+Exclusive+Price' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.hotproduct.query')
request.add_api_param('app_signature', 'sssfffxxgggg')
request.add_api_param('category_ids', '111,222,333')
request.add_api_param('fields', 'app_sale_price,shop_id')
request.add_api_param('keywords', 'mp3')
request.add_api_param('max_sale_price', '33333')
request.add_api_param('min_sale_price', '22222')
request.add_api_param('page_no', '111')
request.add_api_param('page_size', '50')
request.add_api_param('platform_product_type', 'ALL')
request.add_api_param('sort', 'SALE_PRICE_ASC')
request.add_api_param('target_currency', 'USD')
request.add_api_param('target_language', 'EN')
request.add_api_param('tracking_id', 'trackingId')
request.add_api_param('delivery_days', '3')
request.add_api_param('ship_to_country', 'US')
request.add_api_param('promotion_name', 'Business Top Sellers with Exclusive Price')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "resp_result": {
 "result": {
 "current_record_count": "50",
 "total_record_count": "3333",
 "total_page_no": "222",
 "current_page_no": "1",
 "products": [
 {
 "app_sale_price": "362",
 "original_price": "100",
 "product_detail_url": "https://www.aliexpress.com/item/33006951782.html",
 "product_small_image_urls": [],
 "second_level_category_name": "Women\'s Clothing",
 "target_sale_price": "350",
 "second_level_category_id": "333333",
 "discount": "50%",
 "product_main_image_url": "https://ae01.alicdn.com/kf/HTB1tyl7bELrK1Rjy0Fjq6zYXFXaC/Spring-Autumn-mother-daughter-dress-matching-family-outfits-mother-kids-dress-matching-outfits-flamingo-embroidery-1.jpg",
 "first_level_category_id": "1111111",
 "target_sale_price_currency": "USD",
 "target_app_sale_price_currency": "USD",
 "tax_rate": "0.1",
 "original_price_currency": "USD",
 "platform_product_type": "ALL",
 "shop_url": "https://www.aliexpress.com/store/3255036",
 "target_original_price_currency": "USD",
 "product_id": "33006951782",
 "target_original_price": "380",
 "product_video_url": "https://ae01.alicdn.com/kf/HTB1tyl7bELrK1Rjy0Fjq6zYXFXaC/Spring-Autumn-mother-daughter-dress-matching-family-outfits-mother-kids-dress-matching-outfits-flamingo-embroidery-1.jpg",
 "first_level_category_name": "Women\'s Clothing",
 "ship_to_days": "ship to RU in 7 days",
 "promotion_link": "http://s.click.aliexpress.com/e/xxxxx",
 "sku_id": "12000029786932962",
 "evaluate_rate": "92.1%",
 "shop_name": "xx store",
 "sale_price": "15.9",
 "product_title": "Spring Autumn mother daughter dress matching family outfits mother kids dress matching outfits flamingo embroidery 1 to 11 yrs",
 "hot_product_commission_rate": "60%",
 "shop_id": "111111",
 "app_sale_price_currency": "USD",
 "sale_price_currency": "USD",
 "lastest_volume": "300",
 "target_app_sale_price": "330",
 "commission_rate": "3.5%",
 "relevant_market_commission_rate": "10%",
 "promo_code_info": {
 "code_campaigntype": "1",
 "code_availabletime_end": "2020-04-30 23:59:59",
 "code_quantity": "1",
 "code_availabletime_start": "2020-04-01 00:00:00",
 "code_value": "On order over USD 10, get USD 7 off",
 "promo_code": "GMG20207",
 "code_mini_spend": "1",
 "code_promotionurl": "https://s.click.aliexpress.com/e/_xxxxx"
 }
 }
 ]
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```
