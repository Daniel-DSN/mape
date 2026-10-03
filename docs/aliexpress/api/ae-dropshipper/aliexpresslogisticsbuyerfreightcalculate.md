# Freight calculation interface provided for buyers

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 525

## Overview

Freight calculation interface provided for buyers

- **Last modified**: 2022-03-30 15:44:05
- **Views**: 35529
- **Auth type**: 1
- **Path**: `aliexpress.logistics.buyer.freight.calculate`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param_aeop_freight_calculate_for_buyer_d_t_o` | Object | yes | Shipping Calculation Request Parameters |
| `param_aeop_freight_calculate_for_buyer_d_t_o.sku_id` | String | no | skuId must be passed when calculating the choice product |
| `param_aeop_freight_calculate_for_buyer_d_t_o.city_code` | String | no | city code |
| `param_aeop_freight_calculate_for_buyer_d_t_o.country_code` | String | yes | country code |
| `param_aeop_freight_calculate_for_buyer_d_t_o.product_id` | Number | yes | Product ID |
| `param_aeop_freight_calculate_for_buyer_d_t_o.product_num` | Number | yes | Product count |
| `param_aeop_freight_calculate_for_buyer_d_t_o.province_code` | String | no | Province code |
| `param_aeop_freight_calculate_for_buyer_d_t_o.send_goods_country_code` | String | yes | Shipping country |
| `param_aeop_freight_calculate_for_buyer_d_t_o.price` | String | no | commodity price |
| `param_aeop_freight_calculate_for_buyer_d_t_o.price_currency` | String | no | commodity price currency |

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
| `result` | Object | no | result |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list` | Object[] | no | aeopFreightCalculateResultForBuyerDTOList |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.tracking_available` | String | no | tracking available |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.error_code` | Number | no | errorCode |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.estimated_delivery_time` | String | no | Estimated delivery time |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.freight` | Object | no | freight |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.freight.amount` | String | no | amount |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.freight.cent` | Number | no | cent |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.freight.currency_code` | String | no | currencyCode |
| `result.aeop_freight_calculate_result_for_buyer_d_t_o_list.service_name` | String | no | serviceName |
| `result.error_desc` | String | no | errorDesc |
| `result.success` | Boolean | no | success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.logistics.buyer.freight.calculate' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579872' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param_aeop_freight_calculate_for_buyer_d_t_o=%7B%22country_code%22%3A%22RU%22%2C%22price%22%3A%221.89%22%2C%22product_id%22%3A%22777777%22%2C%22city_code%22%3A%2299988777%22%2C%22sku_id%22%3A%2212000000424324%22%2C%22product_num%22%3A%221%22%2C%22send_goods_country_code%22%3A%22CN%22%2C%22province_code%22%3A%22888777%22%2C%22price_currency%22%3A%22USD%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.logistics.buyer.freight.calculate')
request.add_api_param('param_aeop_freight_calculate_for_buyer_d_t_o', '{\\"country_code\\":\\"RU\\",\\"price\\":\\"1.89\\",\\"product_id\\":\\"777777\\",\\"city_code\\":\\"99988777\\",\\"sku_id\\":\\"12000000424324\\",\\"product_num\\":\\"1\\",\\"send_goods_country_code\\":\\"CN\\",\\"province_code\\":\\"888777\\",\\"price_currency\\":\\"USD\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_desc": "product id is needed.",
 "success": "true",
 "aeop_freight_calculate_result_for_buyer_d_t_o_list": [
 {
 "service_name": "CAINIAO_STANDARD",
 "estimated_delivery_time": "5-8day",
 "freight": {
 "amount": "1.0",
 "cent": "1000",
 "currency_code": "USD"
 },
 "error_code": "0",
 "tracking_available": "true"
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
