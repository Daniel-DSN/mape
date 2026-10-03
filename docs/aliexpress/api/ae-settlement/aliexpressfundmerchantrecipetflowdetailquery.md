# 资金账房收支流水详情查询

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1666

## Overview

资金结算账房-收支流水详情查询

- **Last modified**: 2024-08-07 20:48:38
- **Views**: 6446
- **Auth type**: 1
- **Path**: `aliexpress.fund.merchant.recipet.flowdetail.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `orderId` | String | no | order_id |
| `pageSize` | Number | yes | page_size |
| `receiptFlowTypes` | String[] | no | receipt_flow_types |
| `pageNo` | Number | yes | page_no |
| `currency` | String | no | currency |
| `endTimestamp` | Number | no | 大于2020-01-01，结束时间和开始时间相差60天内 |
| `startTimestamp` | Number | no | 大于2020-01-01，结束时间和开始时间相差60天内 |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click <a target='_blank' href='https://developers.aliexpress.com/doc.htm?docId=107468&docType=1'>here</a> for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `data` | Object | no | data |
| `data.totalAmount` | Number | no | totalAmount |
| `data.receiptFlowSums` | Object[] | no | receiptFlowSums |
| `data.receiptFlowSums.currency` | String | no | currency |
| `data.receiptFlowSums.revenueAmountLong` | Number | no | revenueAmountLong |
| `data.receiptFlowSums.expenditureAmountLong` | Number | no | expenditureAmountLong |
| `data.receiptFlowRecords` | Object[] | no | receiptFlowRecords |
| `data.receiptFlowRecords.receiptFlowAmount` | Number | no | receiptFlowAmount |
| `data.receiptFlowRecords.fromIdentityType` | String | no | fromIdentityType |
| `data.receiptFlowRecords.receiptFlowName` | String | no | receiptFlowName |
| `data.receiptFlowRecords.receiptFlowRemark` | String | no | receiptFlowRemark |
| `data.receiptFlowRecords.receiptFlowTime` | Number | no | receiptFlowTime |
| `data.receiptFlowRecords.receiptFlowType` | String | no | receiptFlowType |
| `data.receiptFlowRecords.receiptFlowId` | String | no | receiptFlowId |
| `data.receiptFlowRecords.receiptFlowCurrency` | String | no | receiptFlowCurrency |
| `data.receiptFlowRecords.toIdentityType` | String | no | toIdentityType |
| `data.receiptFlowRecords.tradeOrderId` | String | no | tradeOrderId |
| `data.receiptFlowRecords.revenueAndExpenditureType` | String | no | revenueAndExpenditureType |
| `data.receiptFlowRecords.settleChannel` | String | no | settleChannel |
| `data.success` | Boolean | no | success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.fund.merchant.recipet.flowdetail.query' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051575396' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'orderId=123' \
-d 'pageSize=20' \
-d 'receiptFlowTypes=%5B%5D' \
-d 'pageNo=1' \
-d 'currency=USD' \
-d 'endTimestamp=1685862820059' \
-d 'startTimestamp=1680862820049' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.fund.merchant.recipet.flowdetail.query')
request.add_api_param('orderId', '123')
request.add_api_param('pageSize', '20')
request.add_api_param('receiptFlowTypes', '[]')
request.add_api_param('pageNo', '1')
request.add_api_param('currency', 'USD')
request.add_api_param('endTimestamp', '1685862820059')
request.add_api_param('startTimestamp', '1680862820049')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "code": "0",
  "data": {
    "totalAmount": "123",
    "receiptFlowSums": [
      {
        "currency": "USD",
        "revenueAmountLong": "123",
        "expenditureAmountLong": "123"
      }
    ],
    "receiptFlowRecords": [
      {
        "receiptFlowAmount": "123",
        "fromIdentityType": "SELLER",
        "receiptFlowName": "联盟佣金",
        "tradeOrderId": "123",
        "receiptFlowRemark": "Trade Order 1234, Product 123, EPR_ECO_CONTRIBUTIONS-PKG",
        "receiptFlowTime": "1685611325021",
        "receiptFlowType": "AE_EU_ENVIRONMENT_DEDUCT@AE_EU_ENVIRONMENT_FEE_ITEM@BATCH_DEDUCT",
        "receiptFlowId": "2064655868323658",
        "receiptFlowCurrency": "USD",
        "toIdentityType": "PLATFORM",
        "revenueAndExpenditureType": "EXPENDITURE\\REVENUE",
        "settleChannel": "ALIPAY\\CATEGORY_MARGIN\\IPAY"
      }
    ],
    "success": "success"
  },
  "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `PARAMETER_ERROR` | 该API仅支持POP（自运营）类型卖家，当前授权卖家的业务类型为全托管(ONE_STOP_SERVICE)或本地服务(LOCAL_SERVICE)，不支持调用此接口 | 1. This API only supports POP (self-operated) sellers. If the authorized seller account is a fully-managed (ONE_STOP_SERVICE) or local-service (LOCAL_SERVICE) seller, please use a POP seller account instead; 2. If the seller is confirmed to be POP type, verify that the access token (session) corresponds to the correct POP store account. |
