# Get Promotion Info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 3707

## Overview

Retrieve real-time applicable promotion and coupon information for specified products.

- **Last modified**: 2026-04-07 14:56:56
- **Views**: 5481
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.promotion.info.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `currency` | String | yes | The target currency for displaying coupon values, such as face value and minimum spend. Uses three-letter ISO 4217 currency codes. |
| `target_language` | String | yes | target language: EN、FR、TH、HE、JA、PT、RU、KO、AR、UK、NL、ES、DE、IT、TR、PL |
| `product_id` | String | yes | A list of product IDs, separated by commas. Maximum of 10 IDs per request. |
| `ship_to_country` | String | yes | The destination country for shipping. Supported Countries: AT, BE, CH, CZ, HU, SE, PT, DE, FR, NL, ES, IT, PL, UK, JP, US, CL. |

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
| `result` | Object | yes | result |
| `result.promotion_results` | Object[] | yes | result |
| `result.promotion_results.promotions` | Object[] | yes | promotion |
| `result.promotion_results.promotions.coupon_value_type` | String | yes | Discount type of the coupon. Fixed value: money_off. |
| `result.promotion_results.promotions.promotion_effective_dates` | String | yes | The effective start and end date/time of the promotion in ISO 8601 interval format. The timezone is fixed to Pacific Time (PT). |
| `result.promotion_results.promotions.offer_type` | String | yes | The type of offer. generic_code: a coupon code is required. |
| `result.promotion_results.promotions.money_off_amount` | String | yes | The discount value of the coupon, formatted as a string including the currency. |
| `result.promotion_results.promotions.minimum_purchase_amount` | String | yes | The minimum spending required to use the coupon, formatted as a string including the currency. |
| `result.promotion_results.promotions.redemption_channel` | String | yes | The channel where the coupon can be redeemed. Will be fixed as online. |
| `result.promotion_results.promotions.generic_redemption_code` | String | yes | The actual coupon code that users need to enter at checkout. |
| `result.promotion_results.promotions.product_applicability` | String | yes | Indicates the scope of the promotion. specific_products: applies to specific products; all_products: platform-wide. |
| `result.promotion_results.promotions.long_title` | String | yes | A user-friendly, localized descriptive text for the promotion. |
| `result.promotion_results.product_id` | String | yes | The product ID for which the promotions are being returned. |
| `msg` | String | yes | msg |
| `code` | Number | yes | code |
| `success` | Boolean | yes | Is success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.promotion.info.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051537749' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'currency=USD' \\
-d 'target_language=EN' \\
-d 'product_id=1005006067128597' \\
-d 'ship_to_country=US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.promotion.info.get')
request.add_api_param('currency', 'USD')
request.add_api_param('target_language', 'EN')
request.add_api_param('product_id', '1005006067128597')
request.add_api_param('ship_to_country', 'US')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "promotion_results": [
 {
 "promotions": [
 {
 "redemption_channel": "online",
 "minimum_purchase_amount": "50.00 USD",
 "generic_redemption_code": "AESAVE5",
 "money_off_amount": "5.00 USD",
 "product_applicability": "specific_products",
 "coupon_value_type": "money_off",
 "offer_type": "generic_code",
 "long_title": "$5.00 off on $50.00",
 "promotion_effective_dates": "2026-03-19T03:00:00-07:00/2026-03-26T21:00:00-07:00"
 }
 ],
 "product_id": "1005006067128597"
 }
 ]
 },
 "msg": "msg",
 "code": "0",
 "success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
