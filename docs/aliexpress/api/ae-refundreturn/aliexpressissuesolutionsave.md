# Seller creates/revises a proposal

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Refund&return
- **docId**: 683

## Overview

Seller creates/revises a proposal 


- **Last modified**: 2022-04-07 16:12:58
- **Views**: 3115
- **Auth type**: 1
- **Path**: `aliexpress.issue.solution.save`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param_dto` | Object | no | Detailed parameters are as follows |
| `param_dto.add_seller_solution` | Boolean | yes | Whether to create a new proposal (true = create, false = revise) |
| `param_dto.add_solution_type` | String | no | Proposal type (modifiable only for SNAD disputes): refund (refund only), return_and_refund (return with refund) |
| `param_dto.buyer_login_id` | String | yes | Buyer's login ID |
| `param_dto.buyer_solution_id` | Number | no | Rejected buyer proposal ID (required when creating a new proposal) |
| `param_dto.issue_id` | Number | yes | Dispute ID |
| `param_dto.modify_seller_solution_id` | Number | no | Seller proposal ID to be revised (required when revising a proposal) |
| `param_dto.refund_amount` | String | yes | Amount to create or revise (in CNY) |
| `param_dto.refund_amount_currency` | String | yes | Currency of the amount to create or revise |
| `param_dto.return_good_address_id` | Number | no | Return address ID (required when creating a return proposal) |
| `param_dto.solution_context` | String | yes | Reason / description for the new or revised proposal |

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
| `result_object` | Boolean | no | Returns a success or failure result |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.issue.solution.save' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051599697' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param_dto=%7B%22add_solution_type%22%3A%22return_and_refund%22%2C%22issue_id%22%3A%2222222%22%2C%22solution_context%22%3A%22good%22%2C%22buyer_login_id%22%3A%22tomcs%22%2C%22add_seller_solution%22%3A%22false%22%2C%22refund_amount%22%3A%221.01%22%2C%22return_good_address_id%22%3A%22111111%22%2C%22refund_amount_currency%22%3A%22USD%22%2C%22modify_seller_solution_id%22%3A%2211111%22%2C%22buyer_solution_id%22%3A%221111%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.issue.solution.save')
request.add_api_param('param_dto', '{\\"add_solution_type\\":\\"return_and_refund\\",\\"issue_id\\":\\"22222\\",\\"solution_context\\":\\"good\\",\\"buyer_login_id\\":\\"tomcs\\",\\"add_seller_solution\\":\\"false\\",\\"refund_amount\\":\\"1.01\\",\\"return_good_address_id\\":\\"111111\\",\\"refund_amount_currency\\":\\"USD\\",\\"modify_seller_solution_id\\":\\"11111\\",\\"buyer_solution_id\\":\\"1111\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result_object": "true",
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `4005` | Failed to obtain the solution | Failed to retrieve the plan. Check if a plan exists. |
| `4009` | The input text needs to be non Chinese, with a length of 4-512 | The input text must not be in Chinese and must be 4 to 512 characters long. |
| `4099` | The input text needs to be non Chinese, with a length of 4-512 | The input text must not be in Chinese and must be 4 to 512 characters long. |
| `5000` | Service call failed, please try again later! | Service call failed. Please try again later! |
| `4003` | No permission to view or operate this dispute! | You have no permission to view or handle this dispute! |
