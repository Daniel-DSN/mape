# Query merchant's profile

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 476

## Overview

Query merchant's profile, such as the current quantity of goods in the store, settlement currency, etc

- **Last modified**: 2022-03-28 19:57:41
- **Views**: 6140
- **Auth type**: 1
- **Path**: `aliexpress.merchant.profile.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | channel seller id |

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
| `profile` | Object | no | merchant profile |
| `profile.seller_id` | Number | no | sellerId, numeric only |
| `profile.online_store_product_number` | String | no | current number of store products (online) |
| `profile.auth_store_product_number` | String | no | current number of store products (under review) |
| `profile.limit_store_product_number` | String | no | maximum product limit per store. please perform a preliminary check before listing products: the combined total of a merchant's online products and products currently under review must be less than the store's maximum product limit. limit_store_product_number > online_store_product_number + auth_store_product_number |
| `profile.supply_price_tax_type` | String | no | SUPPLY_PRICE_WITH_TAX/SUPPLY_PRICE_WITHOUT_TAX |
| `profile.country` | String | no | seller's country or region |
| `profile.quotation_currency` | String | no | quotation currencies available to sellers |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.profile.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051583884' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=12345' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.profile.get')
request.add_api_param('channel_seller_id', '12345')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "profile": {
 "country": "CN",
 "limit_store_product_number": "3000",
 "quotation_currency": "USD",
 "supply_price_tax_type": "SUPPLY_PRICE_WITH_TAX",
 "online_store_product_number": "1000",
 "seller_id": "200042360",
 "auth_store_product_number": "12"
 },
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `isv.invalid-authorization-account` | The account which gives the authorization doesn't exist. Please check the authorization account. | Check whether this account is available |
