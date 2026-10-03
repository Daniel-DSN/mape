# Brazil seller invoice upload

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 2006

## Overview

Brazil seller invoice upload, supports upload of XML format NFE invoices by main order ID.

- **Last modified**: 2025-12-23 11:55:36
- **Views**: 1420
- **Auth type**: 1
- **Path**: `aliexpress.trade.tax.invoice.UploadBrazilInvoice`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `originalFileName` | String | yes | Original file name of uploaded file |
| `source` | String | yes | Request source, always fill in "ISV" |
| `invoiceData` | byte[] | yes | Uploaded file content |
| `orderId` | Number | yes | Aliexpress order ID |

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
| `result` | Object | yes | Response result object |
| `result.data` | Object | yes | If upload succeeds, the file will be in successList; if fails, in failList |
| `result.success` | Boolean | yes | Success status |
| `result.error_code` | String | yes | error_code |
| `result.error` | String | yes | error_msg. "There are no [Awaiting shipment] and [Unfrozen] transaction orders" indicates that the current order does not meet the required conditions of being both "Awaiting shipment" and "Unfrozen" |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.tax.invoice.UploadBrazilInvoice' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051576827' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'originalFileName=test_888.xml' \\
-d 'source=ISV' \\
-F 'invoiceData=@IopSdk.img' \\
-d 'orderId=1118013810156440' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.tax.invoice.UploadBrazilInvoice')
request.add_api_param('originalFileName', 'test_888.xml')
request.add_api_param('source', 'ISV')
request.add_file_param('invoiceData',open('/Users/IopSdk.py').read())
request.add_api_param('orderId', '1118013810156440')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {},
 "success": "true",
 "error_code": "error",
 "error": "There are no [Awaiting shipment] and [Unfrozen] transaction orders"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
