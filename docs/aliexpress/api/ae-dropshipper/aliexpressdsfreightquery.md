# Delivery/Freight API

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1579

## Overview

Freight Query API - you can get delivery info from this api/include price, available delivery method

- **Last modified**: 2024-03-04 20:23:41
- **Views**: 11715
- **Auth type**: 1
- **Path**: `aliexpress.ds.freight.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `queryDeliveryReq` | Object | yes | delivery query request |
| `queryDeliveryReq.quantity` | Number | yes | quantity for your request |
| `queryDeliveryReq.shipToCountry` | String | yes | country that ships to |
| `queryDeliveryReq.productId` | String | yes | product_id |
| `queryDeliveryReq.provinceCode` | String | no | The province code, used to query shipping fees for local-to-local products. Please provide either province or provinceCode; do not provide both. |
| `queryDeliveryReq.cityCode` | String | no | The city code. Optional. |
| `queryDeliveryReq.language` | String | yes | language |
| `queryDeliveryReq.locale` | String | yes | locale |
| `queryDeliveryReq.selectedSkuId` | String | yes | selected sku |
| `queryDeliveryReq.currency` | String | yes | currency for calculate the freight fee |
| `queryDeliveryReq.province` | String | no | The province name, used to query shipping fees for local-to-local products. Please provide either province or provinceCode; do not provide both. |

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
| `result` | Object | yes | result |
| `result.msg` | String | yes | error msg |
| `result.delivery_options` | Object[] | yes | list of deliveryOptions |
| `result.delivery_options.shipping_fee_format` | String | yes | format String shipping fee to make it understandable |
| `result.delivery_options.delivery_date_desc` | String | yes | format delivery date estimation |
| `result.delivery_options.code` | String | yes | delivery service code, which is used for place order |
| `result.delivery_options.free_shipping` | Boolean | yes | true means free, false means not free |
| `result.delivery_options.max_delivery_days` | Number | yes | estimated delivery days, max days |
| `result.delivery_options.estimated_delivery_time` | String | yes | delivery estimation |
| `result.delivery_options.min_delivery_days` | Number | yes | estimated delivery days, main days |
| `result.delivery_options.shipping_fee_currency` | String | yes | shipping fee currency |
| `result.delivery_options.ship_from_country` | String | yes | where your sku will ship from |
| `result.delivery_options.company` | String | yes | shipping service company name which you can use to display |
| `result.delivery_options.shipping_fee_cent` | String | yes | shipping fee amount in cent |
| `result.delivery_options.tracking` | Boolean | no | is this shipping option can be tracking |
| `result.delivery_options.mayHavePFS` | Boolean | no | if it can be platFormFreeShipping |
| `result.delivery_options.available_stock` | String | no | available stock for sku |
| `result.delivery_options.guaranteed_delivery_days` | String | no | it is a guaranteed days |
| `result.delivery_options.ddpIncludeVATTax` | String | no | if price include ddp vat tax |
| `result.delivery_options.free_shipping_threshold` | String | no | free shipping threshold |
| `result.code` | Number | yes | status of this request: 200 means success |
| `result.success` | Boolean | yes | true means it is success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.freight.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579241' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'queryDeliveryReq=%7B%22quantity%22%3A%221%22%2C%22shipToCountry%22%3A%22FR%22%2C%22productId%22%3A%223256802900954148%22%2C%22province%22%3A%22Texas%22%2C%22provinceCode%22%3A%22provice%22%2C%22cityCode%22%3A%22city%22%2C%22selectedSkuId%22%3A%2212000023999200390%22%2C%22language%22%3A%22en_US%22%2C%22currency%22%3A%22USD%22%2C%22locale%22%3A%22zh_CN%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.freight.query')
request.add_api_param('queryDeliveryReq', '{\\"quantity\\":\\"1\\",\\"shipToCountry\\":\\"FR\\",\\"productId\\":\\"3256802900954148\\",\\"province\\":\\"Texas\\",\\"provinceCode\\":\\"provice\\",\\"cityCode\\":\\"city\\",\\"selectedSkuId\\":\\"12000023999200390\\",\\"language\\":\\"en_US\\",\\"currency\\":\\"USD\\",\\"locale\\":\\"zh_CN\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg": "Call succeeds",
 "code": "200",
 "success": "true",
 "delivery_options": [
 {
 "code": "CAINIAO_FULFILLMENT_STD",
 "shipping_fee_currency": "USD",
 "free_shipping": "false",
 "mayHavePFS": "false",
 "guaranteed_delivery_days": "100",
 "max_delivery_days": "40",
 "tracking": "true",
 "shipping_fee_format": "US $1.99",
 "free_shipping_threshold": "$10.00",
 "estimated_delivery_time": "null",
 "delivery_date_desc": "null",
 "company": "AliExpress Selection Standard",
 "ship_from_country": "CN",
 "min_delivery_days": "20",
 "available_stock": "100",
 "ddpIncludeVATTax": "true",
 "shipping_fee_cent": "1.99"
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `DELIVERY_NOT_AVAILABLE_TO_YOUR_ADDRESS` | DELIVERY_NOT_AVAILABLE_TO_YOUR_ADDRESS | Logistics cannot be delivered to the specified address |
| `DELIVERY_INFO_EMPTY` | DELIVERY_INFO_EMPTY | The product ID is wrong, please check the product ID |
