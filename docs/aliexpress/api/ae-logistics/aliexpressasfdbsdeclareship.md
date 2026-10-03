# Dbs declare Ship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1438

## Overview

You can use this interface to pack and ship 3PL line orders (non-platform logistics orders).

- **Last modified**: 2023-10-11 14:49:48
- **Views**: 9545
- **Auth type**: 1
- **Path**: `aliexpress.asf.dbs.declareship`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | tradeOrderId |
| `shipmentProviderCode` | String | yes | shipmentProviderCode |
| `trackingNumber` | String | yes | trackingNumber |
| `tradeOrderItemIdList` | Object[] | yes | tradeOrderItemIdList |
| `tradeOrderItemIdList.tradeOrderItemId` | Number | yes | tradeOrderItemId |
| `locale` | String | yes | locale |
| `carrierCode` | String | no | 承运商编码 |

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
| `result.data` | Object | no | data |
| `result.data.tradeOrderId` | Number | no | tradeOrderId |
| `result.data.trackingNumber` | String | no | trackingNumber |
| `result.success` | Boolean | no | success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.dbs.declareship' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051542559' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'shipmentProviderCode=shipmentProviderCode' \\
-d 'trackingNumber=trackingNumber' \\
-d 'tradeOrderItemIdList=%5B%7B%22tradeOrderItemId%22%3A%22tradeOrderItemId%22%7D%5D' \\
-d 'locale=locale' \\
-d 'carrierCode=carrierCode' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.dbs.declareship')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('shipmentProviderCode', 'shipmentProviderCode')
request.add_api_param('trackingNumber', 'trackingNumber')
request.add_api_param('tradeOrderItemIdList', '[{\\"tradeOrderItemId\\":\\"tradeOrderItemId\\"}]')
request.add_api_param('locale', 'locale')
request.add_api_param('carrierCode', 'carrierCode')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "tradeOrderId": "tradeOrderId",
 "trackingNumber": "trackingNumber"
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
