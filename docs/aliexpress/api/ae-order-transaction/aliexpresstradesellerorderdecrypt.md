# Decryption of order details

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 1016

## Overview

get the plaintext information of order.

- **Last modified**: 2022-08-30 20:40:46
- **Views**: 16594
- **Auth type**: 1
- **Path**: `aliexpress.trade.seller.order.decrypt`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `orderId` | String | yes | order id |
| `oaid` | String | yes | oaid |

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
| `result_obj` | Object | yes | result obj |
| `result_obj.buyer_signer_fullname` | String | no | buyer signer fullname |
| `result_obj.phone_number` | String | no | phone number |
| `result_obj.address2` | String | no | This field represents the house number; it is mandatory to collect and use it for fulfillment |
| `result_obj.contact_person` | String | no | This field represents the only valid recipient name |
| `result_obj.detail_address` | String | no | detail address |
| `result_obj.mobile_no` | String | no | mobile no |
| `result_obj.first_name` | String | no | first name |
| `result_obj.contact_email` | String | no | contact email |
| `result_obj.natAddr` | String | no | national address |
| `result_obj.tAN` | String | no | thirdLevelAddressName |
| `result_obj.passportNo` | String | no | passportNo（ZA use this as taxno） |
| `result_code` | Number | yes | result code |
| `result_info` | String | yes | result info |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.seller.order.decrypt' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051571234' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'orderId=8152891820014001' \\
-d 'oaid=MjAwMDQyMzYw-ssfsvnL3Nv%252B%252B54ABsv%252BaoQ' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.seller.order.decrypt')
request.add_api_param('orderId', '8152891820014001')
request.add_api_param('oaid', 'MjAwMDQyMzYw-ssfsvnL3Nv%2B%2B54ABsv%2BaoQ')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "result_info": "The current aid is not the latest aid, please call the encryptPrivacy method to obtain the latest aid!",
 "result_obj": {
 "tAN": "milano",
 "passportNo": "passportNo",
 "address2": "auto create",
 "contact_person": "KR Have Customs",
 "detail_address": "auto create",
 "natAddr": "abcd1234",
 "mobile_no": "01123456789",
 "phone_number": "01123456789",
 "first_name": "aaaa",
 "buyer_signer_fullname": "minjie ma",
 "contact_email": "11111@163.com"
 },
 "result_code": "200",
 "request_id": "0ba2887315178178017221014"
}
```
