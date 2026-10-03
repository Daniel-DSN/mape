# platform logistics transfer offline ship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 2249

## Overview

You can use this interface to declare the shipment of a single order, and this interface supports the delivery of split orders

- **Last modified**: 2026-02-07 18:15:02
- **Views**: 1196
- **Auth type**: 1
- **Path**: `aliexpress.asf.local2local.transfer.to.offline`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | String | yes | TradeOrderId |
| `subTradeOrderList` | Object[] | yes | Suborder information |
| `subTradeOrderList.tradeOrderLineId` | String | yes | tradeOrderLineId |
| `subTradeOrderList.shipmentList` | Object[] | yes | Package information |
| `subTradeOrderList.shipmentList.serviceName` | String | yes | Logistics service code |
| `subTradeOrderList.shipmentList.logisticsNo` | String | yes | Waybill number |
| `subTradeOrderList.shipmentList.carrierCode` | String | no | Carrier code |
| `subTradeOrderList.shipmentList.quantity` | String | no | quantity |
| `sellerId` | Number | yes | sellerId |
| `packageId` | String | no | packageId |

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
| `success` | Boolean | no | success |
| `errorCode` | String | no | errorCode |
| `errorMessage` | String | no | errorMessage |
| `data` | Object | no | data |
| `data.successList` | Object[] | no | successList |
| `data.successList.fulfillmentPackageId` | String | no | fulfillmentPackageId |
| `data.successList.tradeOrderId` | String | no | tradeOrderId |
| `data.successList.trackingNumber` | String | no | trackingNumber |
| `data.successList.shippingServiceCode` | String | no | shippingServiceCode |
| `data.successList.errorCode` | String | no | errorCode |
| `data.successList.errorMsg` | String | no | errorMsg |
| `data.failList` | Object[] | no | failList |
| `data.failList.fulfillmentPackageId` | String | no | fulfillmentPackageId |
| `data.failList.tradeOrderId` | String | no | tradeOrderId |
| `data.failList.trackingNumber` | String | no | trackingNumber |
| `data.failList.shippingServiceCode` | String | no | shippingServiceCode |
| `data.failList.errorCode` | String | no | errorCode |
| `data.failList.errorMsg` | String | no | errorMsg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local2local.transfer.to.offline' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051545657' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'subTradeOrderList=%5B%7B%22tradeOrderLineId%22%3A%22tradeOrderLineId%22%2C%22shipmentList%22%3A%5B%7B%22quantity%22%3A%221%22%2C%22carrierCode%22%3A%22carrierCode%22%2C%22logisticsNo%22%3A%22logisticsNo%22%2C%22serviceName%22%3A%22serviceName%22%7D%2C%7B%22quantity%22%3A%221%22%2C%22carrierCode%22%3A%22carrierCode%22%2C%22logisticsNo%22%3A%22logisticsNo%22%2C%22serviceName%22%3A%22serviceName%22%7D%5D%7D%5D' \\
-d 'sellerId=sellerId' \\
-d 'packageId=FP23111111879810480' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local2local.transfer.to.offline')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('subTradeOrderList', '[{\\"tradeOrderLineId\\":\\"tradeOrderLineId\\",\\"shipmentList\\":[{\\"quantity\\":\\"1\\",\\"carrierCode\\":\\"carrierCode\\",\\"logisticsNo\\":\\"logisticsNo\\",\\"serviceName\\":\\"serviceName\\"},{\\"quantity\\":\\"1\\",\\"carrierCode\\":\\"carrierCode\\",\\"logisticsNo\\":\\"logisticsNo\\",\\"serviceName\\":\\"serviceName\\"}]}]')
request.add_api_param('sellerId', 'sellerId')
request.add_api_param('packageId', 'FP23111111879810480')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "successList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "shippingServiceCode": "shippingServiceCode",
 "trackingNumber": "trackingNumber",
 "errorMsg": "errorMsg"
 }
 ],
 "failList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "shippingServiceCode": "shippingServiceCode",
 "trackingNumber": "trackingNumber",
 "errorMsg": "errorMsg"
 }
 ]
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode",
 "request_id": "0ba2887315178178017221014"
}
```
