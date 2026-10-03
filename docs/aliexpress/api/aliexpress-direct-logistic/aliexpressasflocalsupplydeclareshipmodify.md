# Local supply modify declareship info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1576

## Overview

This interface allows you to modify packages that have been declared shipped

- **Last modified**: 2024-02-29 09:59:54
- **Views**: 8390
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.declareship.modify`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | tradeOrderId |
| `tradeOrderItemIdList` | Number[] | yes | tradeOrderItemIdList |
| `trackingNumber` | String | yes | trackingNumber |
| `modifyTrackingNumber` | String | yes | modifyTrackingNumber |
| `modifyShippingServiceCode` | String | yes | modifyShippingServiceCode |
| `sellerId` | Number | yes | sellerId |
| `carrierCode` | String | no | carrierCode |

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
| `data` | Object | no | data |
| `data.tradeOrderId` | String | no | tradeOrderId |
| `data.solutionCode` | String | no | solutionCode |
| `data.trackingNumber` | String | no | trackingNumber |
| `data.fulfillmentPackageId` | String | no | fulfillmentPackageId |
| `data.success` | Boolean | no | success |
| `data.errorCode` | String | no | errorCode |
| `data.errorMsg` | String | no | errorMsg |
| `success` | Boolean | no | success |
| `errorCode` | String | no | errorCode |
| `errorMessage` | String | no | errorMessage |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.declareship.modify' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051600472' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'tradeOrderItemIdList=tradeOrderItemIdList' \\
-d 'trackingNumber=trackingNumber' \\
-d 'modifyTrackingNumber=modifyTrackingNumber' \\
-d 'modifyShippingServiceCode=modifyShippingServiceCode' \\
-d 'sellerId=sellerId' \\
-d 'carrierCode=carrierCode' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.declareship.modify')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('tradeOrderItemIdList', 'tradeOrderItemIdList')
request.add_api_param('trackingNumber', 'trackingNumber')
request.add_api_param('modifyTrackingNumber', 'modifyTrackingNumber')
request.add_api_param('modifyShippingServiceCode', 'modifyShippingServiceCode')
request.add_api_param('sellerId', 'sellerId')
request.add_api_param('carrierCode', 'carrierCode')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "success": "success",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "trackingNumber": "trackingNumber",
 "solutionCode": "solutionCode",
 "errorMsg": "errorMsg"
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode",
 "request_id": "0ba2887315178178017221014"
}
```
