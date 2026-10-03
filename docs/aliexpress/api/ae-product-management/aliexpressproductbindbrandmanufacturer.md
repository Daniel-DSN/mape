# product bind brand manufacturer or msr eu id

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1662

## Overview

product bind brand manufacturer or msr eu id

- **Last modified**: 2024-08-03 09:52:46
- **Views**: 2660
- **Auth type**: 1
- **Path**: `aliexpress.product.bind.brandmanufacturer`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | channel seller id |
| `product_id` | Number | yes | product id |
| `brand_manufacturer_id` | Number | no | brand manufacturer id |
| `channel` | String | no | Channel (can be queried in this API: global.seller.relation.query) |
| `msr_eu_id` | Number | no | msr eu id |
| `turkey_rep_id` | Number | no | turkey rep id |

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
| `success` | Boolean | no | response success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.bind.brandmanufacturer' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051560526' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'product_id=1005005246838039' \\
-d 'brand_manufacturer_id=20' \\
-d 'channel=AE_GLOBAL' \\
-d 'msr_eu_id=20' \\
-d 'turkey_rep_id=20' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.bind.brandmanufacturer')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('product_id', '1005005246838039')
request.add_api_param('brand_manufacturer_id', '20')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('msr_eu_id', '20')
request.add_api_param('turkey_rep_id', '20')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "success": "true",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `ISP ERROR` | 调用所用的卖家身份（授权账号或传入的卖家ID）与 product_id 商品的实际归属卖家不一致，导致品牌制造商/合规信息绑定被拒绝 | 1) Verify that the product_id belongs to the seller of the access token you are using: re-authorize with the account that actually owns the product, and if you operate as a sub-account, pass the product owner's seller ID (channel_seller_id) or use the main account's token. 2) Ensure at least one of brand_manufacturer_id, msr_eu_id, turkey_rep_id is provided and valid; if you get 'save brand manufacturer or msr eu id error, please try again', it is a transient write conflict - simply retry after a few seconds. |
