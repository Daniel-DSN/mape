# Local supply subDeclareship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1644

## Overview

You can use this interface to declare the shipment of a single order, and this interface supports the delivery of split orders

- **Last modified**: 2024-07-02 09:51:31
- **Views**: 8621
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.sub.declareship`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | String | yes | order id |
| `subTradeOrderList` | Object[] | yes | sub Trade Order List |
| `subTradeOrderList.tradeOrderLineId` | String | yes | sub trade order id |
| `subTradeOrderList.sendType` | String | yes | trade order send type |
| `subTradeOrderList.shipmentList` | Object[] | yes | shipment package list |
| `subTradeOrderList.shipmentList.serviceName` | String | yes | service name |
| `subTradeOrderList.shipmentList.logisticsNo` | String | yes | logistics number |
| `subTradeOrderList.shipmentList.carrierCode` | String | no | carrier code |
| `sellerId` | Number | yes | sellerId |
| `locale` | String | no | language |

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
| `success` | Boolean | no | request success boolean |
| `errorCode` | String | no | error code of request |
| `errorMessage` | String | no | error message of request |
| `data` | Object | no | response data |
| `data.success` | Boolean | no | response data if success value  |
| `data.tradeOrderId` | String | no | order id |
| `data.errorCode` | String | no | error code |
| `data.errorMessage` | String | no | error message |
| `data.subTradeOrderList` | Object[] | no | sub tade order list |
| `data.subTradeOrderList.tradeOrderLineId` | String | no | sub trade order id |
| `data.subTradeOrderList.errorCode` | String | no | error code |
| `data.subTradeOrderList.errorMsg` | String | no | error message |
| `data.subTradeOrderList.sendType` | String | no | trade order send type |
| `data.subTradeOrderList.shipmentList` | Object[] | no | shipment package list |
| `data.subTradeOrderList.shipmentList.success` | String | no | success of item |
| `data.subTradeOrderList.shipmentList.errorCode` | String | no | error code |
| `data.subTradeOrderList.shipmentList.errorMsg` | String | no | error message |
| `data.subTradeOrderList.shipmentList.serviceName` | String | no | service name |
| `data.subTradeOrderList.shipmentList.logisticsNo` | String | no | logistics number |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.sub.declareship' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051600551' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=1111222233335555' \\
-d 'subTradeOrderList=%5B%7B%22sendType%22%3A%22DBS%22%2C%22tradeOrderLineId%22%3A%221111222233334444%22%2C%22shipmentList%22%3A%5B%7B%22carrierCode%22%3A%22OTHER%22%2C%22logisticsNo%22%3A%22DN2382383%22%2C%22serviceName%22%3A%22UPS%22%7D%2C%7B%22carrierCode%22%3A%22OTHER%22%2C%22logisticsNo%22%3A%22DN2382383%22%2C%22serviceName%22%3A%22UPS%22%7D%5D%7D%5D' \\
-d 'sellerId=12344555' \\
-d 'locale=es_ES' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.sub.declareship')
request.add_api_param('tradeOrderId', '1111222233335555')
request.add_api_param('subTradeOrderList', '[{\\"sendType\\":\\"DBS\\",\\"tradeOrderLineId\\":\\"1111222233334444\\",\\"shipmentList\\":[{\\"carrierCode\\":\\"OTHER\\",\\"logisticsNo\\":\\"DN2382383\\",\\"serviceName\\":\\"UPS\\"},{\\"carrierCode\\":\\"OTHER\\",\\"logisticsNo\\":\\"DN2382383\\",\\"serviceName\\":\\"UPS\\"}]}]')
request.add_api_param('sellerId', '12344555')
request.add_api_param('locale', 'es_ES')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "subTradeOrderList": [
 {
 "sendType": "DBS",
 "errorCode": "ERROR_SUS",
 "tradeOrderLineId": "193789233948923",
 "errorMsg": "You parama is error",
 "shipmentList": [
 {
 "success": "true",
 "logisticsNo": "TK12383883",
 "errorCode": "ERROR_SUS",
 "serviceName": "Other ups",
 "errorMsg": "You param is error"
 }
 ]
 }
 ],
 "success": "true",
 "tradeOrderId": "12328379283",
 "errorMessage": "You parama is error",
 "errorCode": "ERROR_SUS"
 },
 "success": "true",
 "errorMessage": "You parama is error",
 "errorCode": "ERROR_SUS",
 "request_id": "0ba2887315178178017221014"
}
```
