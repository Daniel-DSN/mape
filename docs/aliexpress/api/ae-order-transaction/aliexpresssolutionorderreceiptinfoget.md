# Get Order Receipt Info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Order & Transaction
- **docId**: 771

## Overview

Get Order Receipt Info, Support multi stores requirements for Turkey sellers.

- **Last modified**: 2022-04-12 10:40:23
- **Views**: 10198
- **Auth type**: 1
- **Path**: `aliexpress.solution.order.receiptinfo.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param1` | Object | no | query param |
| `param1.order_id` | Number | no | order ID |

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
| `result.country_name` | String | no | English country/region name |
| `result.mobile_no` | String | no | mobile number |
| `result.contact_person` | String | no | Recipient |
| `result.phone_country` | String | no | Phone country/region code |
| `result.phone_area` | String | no | Phone area code |
| `result.province` | String | no | province |
| `result.address` | String | no | address 1 |
| `result.phone_number` | String | no | phone number |
| `result.fax_number` | String | no | Fax number |
| `result.detail_address` | String | no | Street detailed address |
| `result.city` | String | no | city |
| `result.country` | String | no | country/region |
| `result.address2` | String | no | address 2 |
| `result.fax_country` | String | no | Fax country/region code |
| `result.zip` | String | no | Postal code |
| `result.fax_area` | String | no | Fax area code |
| `result.localized_address` | String | no | localized address, currently for buyer whose address is in Russia. |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.order.receiptinfo.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051571087' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param1=%7B%22order_id%22%3A%22123456789%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.order.receiptinfo.get')
request.add_api_param('param1', '{\\"order_id\\":\\"123456789\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "zip": "400120",
 "country": "RU",
 "address": "address 001",
 "contact_person": "Mark",
 "city": "Babenki",
 "address2": "address 001",
 "detail_address": "center street No.99",
 "mobile_no": "4679974",
 "fax_number": "88688436",
 "fax_area": "203",
 "province": "Moscow",
 "country_name": "Russian Federation",
 "phone_country": "04",
 "localized_address": "г. Москва",
 "phone_number": "88688435",
 "fax_country": "400120",
 "phone_area": "12345"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
