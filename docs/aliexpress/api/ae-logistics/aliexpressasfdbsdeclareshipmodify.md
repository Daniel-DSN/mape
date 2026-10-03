# Modify dbs declare Ship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1439

## Overview

You can use this interface to modify the shipment records of the Dbs declare Ship interface. Please note that you can only modify it twice within ten days after the first shipment. Also, please do not use this interface to modify platform logistics orders.

- **Last modified**: 2023-10-11 14:50:00
- **Views**: 3901
- **Auth type**: 1
- **Path**: `aliexpress.asf.dbs.declare.ship.modify`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | String | yes | tradeOrderId |
| `newShipmentProviderCode` | String | yes | newShipmentProviderCode |
| `newTrackingNumber` | String | yes | newTrackingNumber |
| `locale` | String | yes | locale |
| `oldTrackingNumber` | String | yes | oldTrackingNumber |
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
| `result.success` | Boolean | no |  success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.dbs.declare.ship.modify' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051543609' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'newShipmentProviderCode=SPAIN_LOCAL_CORREOORDINARIO' \\
-d 'newTrackingNumber=newTrackingNumber' \\
-d 'locale=es_ES' \\
-d 'oldTrackingNumber=oldTrackingNumber' \\
-d 'carrierCode=carrierCode' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.dbs.declare.ship.modify')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('newShipmentProviderCode', 'SPAIN_LOCAL_CORREOORDINARIO')
request.add_api_param('newTrackingNumber', 'newTrackingNumber')
request.add_api_param('locale', 'es_ES')
request.add_api_param('oldTrackingNumber', 'oldTrackingNumber')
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
 "success": " success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
