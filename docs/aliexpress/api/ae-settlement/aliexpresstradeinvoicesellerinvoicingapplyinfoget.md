# AE Tax: Invoice Request Query (Seller to Buyer)

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1788

## Overview

Invoice Issuance Scenario: Provide an API for querying invoice requests, with asynchronous invoicing by the merchant and synchronization to the settlement tax system upon completion.



- **Last modified**: 2025-02-15 03:46:34
- **Views**: 3166
- **Auth type**: 1
- **Path**: `aliexpress.trade.invoice.sellerInvoicingApplyInfo.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | param0 |
| `param0.orderId` | String | yes | order_id |
| `param0.customerId` | String | yes | customer_id. |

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
| `data` | Object | yes | data |
| `data.country` | String | yes | country |
| `data.address` | String | yes | address |
| `data.city` | String | yes | city |
| `data.orderId` | String | yes | order_id |
| `data.addressType` | String | yes | address_type |
| `data.companyName` | String | yes | company_name |
| `data.postalCode` | String | yes | postal_code |
| `data.customerName` | String | yes | customer_name |
| `data.countryCode` | String | yes | country_code |
| `data.customerId` | String | yes | customer_id |
| `data.state` | String | yes | state |
| `data.taxNo` | String | yes | tax_no |
| `data.email` | String | yes | email |
| `errorCode` | String | yes | error_code |
| `succeeded` | Boolean | yes | succeeded |
| `errorMsg` | String | yes | error_msg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.invoice.sellerInvoicingApplyInfo.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051573467' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22orderId%22%3A%228197713881212202%22%2C%22customerId%22%3A%22us1001278184lzaae%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.invoice.sellerInvoicingApplyInfo.get')
request.add_api_param('param0', '{\\"orderId\\":\\"8197713881212202\\",\\"customerId\\":\\"us1001278184lzaae\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "country": "United States",
 "address": "N 1st ST, aa",
 "city": "Abbeville",
 "orderId": "null",
 "addressType": "INDIVIDUAL",
 "companyName": "null",
 "postalCode": "14802",
 "customerName": "A b C d",
 "countryCode": "US",
 "customerId": "null",
 "state": "Alabama",
 "taxNo": "null",
 "email": "ae_test_us_001@163.com"
 },
 "errorCode": "null",
 "request_id": "0ba2887315178178017221014",
 "succeeded": "true",
 "errorMsg": "null"
}
```
