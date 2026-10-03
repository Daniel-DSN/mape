# aliexpress.customize.product.query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1783

## Overview

查询定制商品可定制商品/已定制商品列表

- **Last modified**: 2025-02-13 17:19:23
- **Views**: 2092
- **Auth type**: 1
- **Path**: `aliexpress.customize.product.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param1` | Object | yes | 入参 |
| `param1.product_id` | Number | no | 商品ID |
| `param1.page_size` | Number | no | 分页大小，最大20 |
| `param1.product_name` | String | no | 商品标题 |
| `param1.tab` | String | yes | 可加入：UNJOIN-；已加入：JOINED |
| `param1.page_no` | Number | no | 第几页 |
| `param1.category_id` | Number | no | 类目ID |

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
| `result.success` | String | yes | 接口调用结果true or false |
| `result.model` | Object | yes | 返回的数据 |
| `result.model.data_list` | Object[] | yes | 返回的列表数据 |
| `result.model.data_list.cro_reject_reason` | String | yes | 审核驳回原因 |
| `result.model.data_list.product_id` | Number | yes | 商品ID |
| `result.model.data_list.audit_status` | String | yes | 商品状态包括：审核驳回reject、审核通过pass，审核中approving |
| `result.model.data_list.cus_product_form` | String | no | 定制类型 |
| `result.model.data_list.product_type` | String | no | 商品类型 |
| `result.model.page_info` | Object | yes | 分页信息 |
| `result.model.page_info.current` | Number | yes | 当前页 |
| `result.model.page_info.total` | Number | yes | 总数量 |
| `result.model.page_info.page_size` | Number | yes | 分页大小 |
| `result.msg_info` | String | no | 错误信息 |
| `result.msg_code` | String | no | 错误码 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.customize.product.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051555541' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param1=%7B%22tab%22%3A%22UNJOIN%22%2C%22category_id%22%3A%22201248108%22%2C%22product_id%22%3A%221005007245224871%22%2C%22page_no%22%3A%221%22%2C%22product_name%22%3A%22testItemName%22%2C%22page_size%22%3A%2210%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.product.query')
request.add_api_param('param1', '{\\"tab\\":\\"UNJOIN\\",\\"category_id\\":\\"201248108\\",\\"product_id\\":\\"1005007245224871\\",\\"page_no\\":\\"1\\",\\"product_name\\":\\"testItemName\\",\\"page_size\\":\\"10\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg_code": "msg_code",
 "success": "true",
 "msg_info": "msg_info",
 "model": {
 "data_list": [
 {
 "cro_reject_reason": "The content contains platform control information, such as politically sensitive terms.",
 "product_type": "pop",
 "cus_product_form": "with_pic_cus_product",
 "product_id": "1005007029954006",
 "audit_status": "reject"
 }
 ],
 "page_info": {
 "current": "1",
 "total": "1",
 "page_size": "20"
 }
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
