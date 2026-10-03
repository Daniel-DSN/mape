# Order Shipping Service Query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1432

## Overview

You can use this interface to query the logistics service information on the order, including logistics service code, logistics service name, and logistics service type (DBS or platform logistics mode). You can use this information to help you decide whether to use the DBS mode or platform logistics mode for shipping this order.

- **Last modified**: 2023-10-11 14:43:31
- **Views**: 5941
- **Auth type**: 1
- **Path**: `aliexpress.asf.order.shipping.service.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | tradeOrderId |
| `locale` | String | yes | locale |
| `tradeOrderItemIdList` | Number[] | yes | tradeOrderItemIdList |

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
| `result` | Object | no | 123 |
| `result.success` | Boolean | no | 123 |
| `result.errorMessage` | String | no | 123 |
| `result.errorCode` | String | no | 123 |
| `result.data` | Object | no | 123 |
| `result.data.orderShippingServiceList` | Object[] | no | orderShippingServiceList |
| `result.data.orderShippingServiceList.tradeOrderItemId` | String | no | tradeOrderItemId |
| `result.data.orderShippingServiceList.shipmentServiceCode` | String | no | shipmentServiceCode |
| `result.data.orderShippingServiceList.shipmentServiceName` | String | no | shipmentServiceName |
| `result.data.orderShippingServiceList.shipmentServiceDeliveryMode` | String | no | shipmentServiceDeliveryMode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.order.shipping.service.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051538810' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=123' \\
-d 'locale=123' \\
-d 'tradeOrderItemIdList=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.order.shipping.service.get')
request.add_api_param('tradeOrderId', '123')
request.add_api_param('locale', '123')
request.add_api_param('tradeOrderItemIdList', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "orderShippingServiceList": [
 {
 "shipmentServiceDeliveryMode": "123",
 "tradeOrderItemId": "123",
 "shipmentServiceCode": "123",
 "shipmentServiceName": "123"
 }
 ]
 },
 "success": "123",
 "errorMessage": "123",
 "errorCode": "123"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
