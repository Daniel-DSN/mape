# Platform logistics order document query.

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1972

## Overview

You can use this API to print waybills for packages that have already been packed for platform logistics orders. The returned message is a byte array data encoded in base64. Please use base64 to decode the data in the "bytes" field to obtain the waybill byte data. Please note that this API should not be used to print waybills for DBS orders, and currently only supports printing waybills.

- **Last modified**: 2025-09-16 02:54:51
- **Views**: 2254
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.platform.logistics.document.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `documentType` | String | yes | Print the waybill：WAY_BILL， Print the picking list：PICKING_ORDER, Print the handover form：HANDOVER Print the waybill and the picking list：PICKING_ORDER_AND_WAY_BILL |
| `fileType` | String | no | This field represents the type of data returned for the file you need to print, currently only supporting PDF format. Therefore, please do not fill in this field for now as it is a reserved field. |
| `queryDocumentRequestList` | Object[] | yes | queryDocumentRequestList |
| `queryDocumentRequestList.tradeOrderId` | Number | yes | Trade Order Id |
| `queryDocumentRequestList.trackingNumber` | String | no | Tracking Number |
| `queryDocumentRequestList.packageId` | String | no | Package Id |
| `locale` | String | yes | locale |
| `channelSellerId` | String | no | channel Seller Id |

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
| `result.data.bytes` | String | no | Base64 encoded string |
| `result.data.fileUrl` | String | no | File download link (not recommended to use, it will verify the seller's login status) |
| `result.success` | Boolean | no | success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.platform.logistics.document.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051601606' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'documentType=WAY_BILL' \\
-d 'fileType=HTML' \\
-d 'queryDocumentRequestList=%5B%7B%22tradeOrderId%22%3A%221116072020216440%22%2C%22packageId%22%3A%22FP1112612851119001%22%2C%22trackingNumber%22%3A%22AN260041745BR%22%7D%5D' \\
-d 'locale=locale' \\
-d 'channelSellerId=200042360' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.platform.logistics.document.query')
request.add_api_param('documentType', 'WAY_BILL')
request.add_api_param('fileType', 'HTML')
request.add_api_param('queryDocumentRequestList', '[{\\"tradeOrderId\\":\\"1116072020216440\\",\\"packageId\\":\\"FP1112612851119001\\",\\"trackingNumber\\":\\"AN260041745BR\\"}]')
request.add_api_param('locale', 'locale')
request.add_api_param('channelSellerId', '200042360')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "bytes": "Case：JVBERi0xLjQKJeLjz9MKMiAwIG9iago8PC9MZW5ndGggNDkvRmlsdGVyL0ZsY",
 "fileUrl": "https://fbprivacy.aliexpress.com/pf-x/S326cb7e67f3b433e85245601647cd331H.pdf"
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
