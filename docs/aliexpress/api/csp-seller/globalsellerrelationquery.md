# Obtain seller account list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: CSP-Seller
- **docId**: 1014

## Overview

Obtain seller account relationship list

- **Last modified**: 2022-08-23 11:18:51
- **Views**: 19818
- **Auth type**: 1
- **Path**: `global.seller.relation.query`
- **Method**: `get`

## Request parameters

_(none)_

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
| `seller_relation_list` | Object[] | yes | Channel account list |
| `seller_relation_list.channel_seller_id` | Number | yes | Channel sellerId |
| `seller_relation_list.seller_id` | Number | yes | Global sellerId |
| `seller_relation_list.channel_currency` | String | yes | Channel product currency |
| `seller_relation_list.channel` | String | yes | Channel identifier |
| `seller_relation_list.channel_shop_name` | String | yes | Channel store name |
| `seller_relation_list.business_type` | String | no | Business type: ONE_STOP_SERVICE; POP_CHOICE； LOCAL_SERVICE: AliExpress direct |
| `success` | Boolean | yes | success |
| `global_currency` | String | yes | Global product currency |

## Request example (cURL)

```bash
curl -X GET url + 'global.seller.relation.query?timestamp=1791051603361&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('global.seller.relation.query','GET')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "seller_relation_list": [
 {
 "channel_currency": "EUR",
 "channel_shop_name": "Presente prueba tienda oficial",
 "business_type": "ONE_STOP_SERVICE",
 "channel_seller_id": "4000008",
 "channel": "ARISE_ES",
 "seller_id": "266556"
 }
 ],
 "global_currency": "USD",
 "code": "0",
 "success": "true",
 "request_id": "0ba2887315178178017221014"
}
```
