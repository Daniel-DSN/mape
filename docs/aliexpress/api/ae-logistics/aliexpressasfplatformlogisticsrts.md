# Platform logistics ready to ship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1435

## Overview

You can use this interface to ship packages that have already been packed for platform logistics orders. After this operation, logistics will come to collect the packages. Please note that this interface should not be used for DBS packages.

- **Last modified**: 2023-10-11 14:47:20
- **Views**: 3699
- **Auth type**: 1
- **Path**: `aliexpress.asf.platform.logistics.rts`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | Trade Order Id |
| `locale` | String | yes | language |
| `trackingNumber` | String | no | Mail No |
| `packageId` | String | no | Package Id |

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
| `result.data.tradeOrderId` | Number | no | Trade Order Id |
| `result.data.trackingNumber` | String | no | Mail No |
| `result.success` | Boolean | no |  success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.platform.logistics.rts' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051540500' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'locale=es_ES' \\
-d 'trackingNumber=trackingNumber' \\
-d 'packageId=packageId' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.platform.logistics.rts')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('locale', 'es_ES')
request.add_api_param('trackingNumber', 'trackingNumber')
request.add_api_param('packageId', 'packageId')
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
 "success": " true",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
