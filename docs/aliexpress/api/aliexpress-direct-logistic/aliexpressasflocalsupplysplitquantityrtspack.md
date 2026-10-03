# Packaging-Support sub-order selection quantity

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1976

## Overview

Logistics order creation can be carried out using the current interface, which supports splitting the quantity of sub-orders for shipment

- **Last modified**: 2025-09-17 14:24:57
- **Views**: 2471
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.split.quantity.rts.pack`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `sellerId` | String | yes | sellerId |
| `tradeOrderId` | Number | yes | tradeOrderId |
| `tradeOrderItemSupportItemDTOS` | Object[] | yes | tradeOrderItemSupportItemDTOS |
| `tradeOrderItemSupportItemDTOS.tradeOrderItemId` | Number | yes | tradeOrderItemId |
| `tradeOrderItemSupportItemDTOS.quantity` | Number | yes | quantity |
| `addressId` | Number | yes | addressId |
| `refundAddressId` | String | no | refundAddressId |
| `sendOption` | String | no | sendOption |
| `solutionCode` | String | no | solutionCode |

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
| `success` | Boolean | no | result |
| `errorCode` | String | no | errorCode |
| `errorMessage` | String | no | errorMessage |
| `data` | Object | no | data |
| `data.trackingNumber` | String | no | trackingNumber |
| `data.fulfillmentPackageId` | String | no | PackageId |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.split.quantity.rts.pack' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051601029' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'sellerId=sellerId' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'tradeOrderItemSupportItemDTOS=%5B%7B%22quantity%22%3A%22quantity%22%2C%22tradeOrderItemId%22%3A%22tradeOrderItemId%22%7D%5D' \\
-d 'addressId=addressId' \\
-d 'refundAddressId=refundAddressId' \\
-d 'sendOption=sendOption' \\
-d 'solutionCode=solutionCode' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.split.quantity.rts.pack')
request.add_api_param('sellerId', 'sellerId')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('tradeOrderItemSupportItemDTOS', '[{\\"quantity\\":\\"quantity\\",\\"tradeOrderItemId\\":\\"tradeOrderItemId\\"}]')
request.add_api_param('addressId', 'addressId')
request.add_api_param('refundAddressId', 'refundAddressId')
request.add_api_param('sendOption', 'sendOption')
request.add_api_param('solutionCode', 'solutionCode')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "fulfillmentPackageId": "FP23131231231",
 "trackingNumber": "1231231231231231"
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode",
 "request_id": "0ba2887315178178017221014"
}
```
