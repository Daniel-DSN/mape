# Online packaging and shipment.

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1434

## Overview

Online packaging and shipment.

- **Last modified**: 2023-10-11 14:45:21
- **Views**: 4897
- **Auth type**: 1
- **Path**: `aliexpress.asf.shipment.pack`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | tradeOrderId |
| `tradeOrderItemIdList` | Object[] | yes | tradeOrderItemIdList |
| `tradeOrderItemIdList.tradeOrderItemId` | Number | yes | tradeOrderItemId |
| `addressId` | String | yes | addressId |
| `sendOption` | String | no | sendOption |
| `locale` | String | yes | 多语言 |
| `solutionCode` | String | no | line code（Required in South Korea） |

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
| `result.errorCode` | String | no | errorCode |
| `result.errorMessage` | String | no | errorMessage |
| `result.success` | Boolean | no | success |
| `result.data` | Object | no | data |
| `result.data.packageId` | String | no | packageId |
| `result.data.trackingNumber` | String | no | trackingNumber |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.shipment.pack' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547030' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=123' \\
-d 'tradeOrderItemIdList=%5B%7B%22tradeOrderItemId%22%3A%22123%22%7D%5D' \\
-d 'addressId=3000012313213' \\
-d 'sendOption=null' \\
-d 'locale=en_US' \\
-d 'solutionCode=AE_KR_DBS_Hanjin' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.shipment.pack')
request.add_api_param('tradeOrderId', '123')
request.add_api_param('tradeOrderItemIdList', '[{\\"tradeOrderItemId\\":\\"123\\"}]')
request.add_api_param('addressId', '3000012313213')
request.add_api_param('sendOption', 'null')
request.add_api_param('locale', 'en_US')
request.add_api_param('solutionCode', 'AE_KR_DBS_Hanjin')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "packageId": "123",
 "trackingNumber": "1234"
 },
 "success": "true",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
