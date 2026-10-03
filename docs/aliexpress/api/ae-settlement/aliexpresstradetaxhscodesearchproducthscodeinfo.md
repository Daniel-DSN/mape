# TBD

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**:  AE-Settlement
- **docId**: 1820

## Overview

TBD

- **Last modified**: 2025-04-16 17:32:39
- **Views**: 2455
- **Auth type**: 1
- **Path**: `aliexpress.trade.tax.hscode.searchProductHscodeInfo`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `language` | String | yes | 多语言,中文:zh_CN, 英文en_US |
| `tax_type` | String | yes | taxType,本次传递"DUTY" |
| `key_words` | String | no | 文本搜索关键词 |
| `product_id` | String | yes | 商品id |
| `hs_code` | String | no | hsCode搜索关键词 |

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
| `result` | Object | yes | 结果 |
| `result.data` | Object[] | yes | 数据 |
| `result.data.hs_code_desc` | String | yes | hsCode描述 |
| `result.data.hs_code` | String | yes | hscode |
| `result.data.multi_lang_hs_code_desc` | String | yes | hsCode描述_多语言 |
| `result.data.language_name` | String | yes | 多语言语种 |
| `result.success` | Boolean | yes | 是否成功请求 |
| `result.error_code` | String | yes | 错误码 |
| `result.error` | String | yes | 错误信息 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.trade.tax.hscode.searchProductHscodeInfo' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051574925' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'language=zh_CN' \\
-d 'tax_type=DUTY' \\
-d 'key_words=null' \\
-d 'product_id=1005008819574071' \\
-d 'hs_code=12' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.trade.tax.hscode.searchProductHscodeInfo')
request.add_api_param('language', 'zh_CN')
request.add_api_param('tax_type', 'DUTY')
request.add_api_param('key_words', 'null')
request.add_api_param('product_id', '1005008819574071')
request.add_api_param('hs_code', '12')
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
 "hs_code_desc": "Soybeans, whether or not broken: Seed",
 "language_name": "zh_CN",
 "multi_lang_hs_code_desc": "大豆,不论是否破碎: 种子",
 "hs_code": "1201100000"
 }
 ],
 "success": "true",
 "error_code": "null",
 "error": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
