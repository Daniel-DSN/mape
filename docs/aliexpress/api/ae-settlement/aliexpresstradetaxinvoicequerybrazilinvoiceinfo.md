# Brazil Seller Invoice Query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 2005

## Overview

This API supports batch querying of parsed invoice content by main order ID (maximum 20 orders per request).

● If results are returned: The seller has uploaded the invoice
● If no results are returned: The seller has not uploaded the invoice



- **Last modified**: 2025-12-23 11:54:35
- **Views**: 1339
- **Auth type**: 1
- **Path**: `aliexpress.trade.tax.invoice.queryBrazilInvoiceInfo`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `trade_order_id_list` | String[] | yes | List of order IDs, supports batch query, but cannot exceed 20 elements per request. |
| `source` | String | yes | Request source, always fill in "ISV" |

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
| `result` | Object | yes | Response result object containing the complete data structure, including data (content) and pageInfo (pagination information) |
| `result.data` | Object | yes | Core Field List 1. status - Invoice Status Type: String Description: Indicates the review status of the invoice Example: "REVIEW_SUCCESS" (Review successful) Field Path: dataSource[].status 2. nfeTotalValue - Invoice Total Amount Type: Object Description: Total amount of the NFE invoice, including currency information Example: amount: 128.5, currencyCode: "BRL" (128.5 Brazilian Real) Field Path: dataSource[].nfeTotalValue.amount and dataSource[].nfeTotalValue.currencyCode 3. invoiceNumber - Invoice Number Type: String Description: The invoice number of the NFE Example: "12345" Field Path: dataSource[].invoiceNumber 4. invoiceKey - Invoice Key Type: String Description: The unique identification key of the NFE invoice (44 digits) Example: "35210812345678000123550010000123451234567890" Field Path: dataSource[].invoiceKey 5. sender_cnpj - Sender Tax ID (CNPJ) Type: String Description: The CNPJ tax ID of the sender (seller) Example: "12345678000123" Field Path: dataSource[].extendInfo.sender_cnpj 6. sender_ie - Sender IE Number Type: String Description: The state registration number (Inscrição Estadual) of the sender Example: "123456789012" Field Path: dataSource[].extendInfo.sender_ie 7. recipient_cpf - Recipient Tax ID (CPF) Type: String Description: The CPF tax ID of the recipient (buyer) Example: "12345678901" Field Path: dataSource[].extendInfo.recipient_cpf 8. printInvoiceDate - Invoice Issue Date Type: Long (Timestamp) Description: The print/issue date of the invoice, Unix timestamp in milliseconds Example: 1634567890000 (Corresponds to: 2021-10-18) Field Path: dataSource[].printInvoiceDate |
| `result.success` | Boolean | yes | Indicates whether the request was successful. true means success, false means failure |
| `result.error_code` | String | yes | Error code. Returns the specific error type identifier when the request fails |
| `result.error` | String | yes | Error message. Returns detailed error description when the request fails |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.tax.invoice.queryBrazilInvoiceInfo' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051573496' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'trade_order_id_list=%5B%221118013810220%22%5D' \\
-d 'source=ISV' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.tax.invoice.queryBrazilInvoiceInfo')
request.add_api_param('trade_order_id_list', '[\\"1118013810220\\"]')
request.add_api_param('source', 'ISV')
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
 "error_code": "QUERY_ERROR",
 "error": "request fail"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
