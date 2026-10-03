# Seller basic information and  channel list query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1813

## Overview

Seller basic information and channel seller list query

- **Last modified**: 2025-04-11 21:02:30
- **Views**: 3003
- **Auth type**: 1
- **Path**: `global.seller.channel.info.get`
- **Method**: `GET/POST`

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
| `result` | Object | yes | result |
| `result.data` | Object | yes | data |
| `result.data.bStore` | Boolean | no |  Is it bStore |
| `result.data.country` | String | no | country of primary seller |
| `result.data.seller_id` | Number | no | 2618468003 |
| `result.data.global_currency` | String | no | quotation currency of primary seller |
| `result.data.seller_relation_list` | Object[] | no | seller_relation_list |
| `result.data.seller_relation_list.channel_seller_id` | Number | no | channel seller id |
| `result.data.seller_relation_list.channel_currency` | String | no | quotation currency of channel seller |
| `result.data.seller_relation_list.channel` | String | no | channel type，eg：AE_GLOBAL,AE_LOCAL,ARISE_ES，LAZADA_MY，DARAZ_PK |
| `result.data.seller_relation_list.channel_shop_name` | String | no | channel seller shop name |
| `result.data.seller_relation_list.business_type` | String | no | business type,eg：POP,POP_CHOICE，LOCAL_SERVICE，ONE_STOP_SERVICE，LAZADA，MIRAVIA，DARAZ，SELF_OPERATED |
| `result.success` | Boolean | yes | is success |
| `result.msg_info` | String | yes | PARAMS ILLEGAL |
| `result.msg_code` | String | yes | PARAMS_ILLEGAL |

## Request example (cURL)

```bash
curl -X POST url + 'global.seller.channel.info.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051583428' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('global.seller.channel.info.get')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg_code": "PARAMS_ILLEGAL",
 "data": {
 "country": "KR",
 "global_currency": "KRW",
 "seller_relation_list": [
 {
 "channel_currency": "KRW",
 "channel_shop_name": "Robo\&\&rock Shop11040 Store",
 "business_type": "POP",
 "channel_seller_id": "6043327093",
 "channel": "AE_GLOBAL"
 }
 ],
 "bStore": "true",
 "seller_id": "2618468003"
 },
 "success": "true",
 "msg_info": "参数异常:sellerId required"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
