# 资金账房收支配置查询

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1667

## Overview

资金结算账房的收支配置查询

- **Last modified**: 2024-08-07 20:48:58
- **Views**: 2806
- **Auth type**: 1
- **Path**: `aliexpress.fund.merchant.recipet.config.query`
- **Method**: `GET/POST`

## Request parameters

_(none)_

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
| `result` | Object | yes | result |
| `result.data` | Object[] | yes | data |
| `result.data.code` | String | yes | code |
| `result.data.name` | String | yes | name |
| `result.success` | Boolean | yes | success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.fund.merchant.recipet.config.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051575377' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.fund.merchant.recipet.config.query')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": [
 {
 "code": "POP_JIT_PUNISH_RETURN@POP_JIT_PUNISH_RETURN_ITEM@WITHDRAW",
 "name": "对月度及时率高于95%的店铺依据《全球速卖通发货管理规范》进行罚扣金额返还。规则名超链接：https://rule.aliexpress.com/rule-channels/36963666/124459802"
 }
 ],
 "success": "true"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
