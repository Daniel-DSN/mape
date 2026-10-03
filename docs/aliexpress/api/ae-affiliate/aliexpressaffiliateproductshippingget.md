# Get Product Shipping Info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 1692

## Overview

Get the shipping info of the product. The required information for the input parameters can be obtained from the product query API.


- **Last modified**: 2024-08-27 18:27:52
- **Views**: 27539
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.product.shipping.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_id` | Number | yes | Product ID |
| `sku_id` | Number | yes | SKU ID |
| `ship_to_country` | String | yes | The Ship to country. Filter products that can be sent to that country; Returns the price according to the country’s tax rate policy. |
| `target_currency` | String | yes | The target currency: USD, GBP, CAD, EUR, UAH, MXN, TRY, RUB, BRL, AUD, INR, JPY, IDR, SEK, KRW, ILS, THB, CLP, VND |
| `target_sale_price` | String | yes | Non-App sale price in target currency |
| `target_language` | String | yes | target language: EN,RU,PT,ES,FR,ID,IT,TH,JA,AR,VI,TR,DE,HE,KO,NL,PL,MX,CL,IN |
| `tax_rate` | String | yes | Product tax rate |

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
| `resp_result` | Object | yes | Respond results |
| `resp_result.result` | Object | yes | Details of response results |
| `resp_result.result.max_delivery_days` | String | yes | The maximum estimated number of days for delivery |
| `resp_result.result.ship_from_country` | String | yes | The country from which the product is shipped |
| `resp_result.result.shipping_fee` | String | yes | The shipping cost of the product delivery_days	String	The estimated number of days for delivery |
| `resp_result.result.min_delivery_days` | String | yes | The minimum estimated number of days for delivery |
| `resp_result.result.delivery_days` | String | yes | The estimated number of days for delivery |
| `resp_result.resp_msg` | String | yes | Status description of response result |
| `resp_result.resp_code` | Number | yes | Respond status code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.product.shipping.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051535492' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_id=33006951782' \\
-d 'sku_id=12000029786932962' \\
-d 'ship_to_country=CN' \\
-d 'target_currency=USD' \\
-d 'target_sale_price=100.03' \\
-d 'target_language=en' \\
-d 'tax_rate=0.1' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.product.shipping.get')
request.add_api_param('product_id', '33006951782')
request.add_api_param('sku_id', '12000029786932962')
request.add_api_param('ship_to_country', 'CN')
request.add_api_param('target_currency', 'USD')
request.add_api_param('target_sale_price', '100.03')
request.add_api_param('target_language', 'en')
request.add_api_param('tax_rate', '0.1')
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
 "shipping_fee": "20.03",
 "delivery_days": "5",
 "max_delivery_days": "7",
 "ship_from_country": "CN",
 "min_delivery_days": "3"
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```
