# get size chart template by type

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1611

## Overview

get size chart template by type

- **Last modified**: 2024-04-18 17:08:04
- **Views**: 2689
- **Auth type**: 1
- **Path**: `aliexpress.postproduct.redefining.getsizechartinfobytype`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | 渠道seller id,不填则默认使用当前登录卖家id （可以在这个API中查询：global.seller.relation.query) |
| `type` | String | yes | 尺码模版大类，clothings("女装"),shoesnew("鞋类"),men_clothings_new("男装"),underwear_women_new("女内衣"),underwear_men_new("男内衣"),shoes_children_new("童鞋") |
| `subType` | String | yes | 尺码小类，WOMENS_BOTTOMS("女式下装"), WOMENS_SWIMWEAR("女式泳装"), WOMENS_OUTERWEAR("女士外套"), WOMENS_JUMPSUITS("女士连体裤"), WOMENS_BODAYSUITS("女士紧身衣"), WOMENS_SKIRTS("女士短裙"), WOMENS_TOPS("女上装"), DRESSES("连衣裙"), PLUS_SIZE_WOMENS_BOTTOMS("大码-女式下装"), PLUS_SIZE_WOMENS_SWIMWEAR("大码-女式泳装"), PLUS_SIZE_WOMENS_OUTERWAER("大码-女士外套"), PLUS_SIZE_WOMENS_JUMPSUITS("大码-女士连体裤"), PLUS_SIZE_WOMENS_BODAYSUITS("大码-女士紧身衣"), PLUS_SIZE_WOMENS_SKIRTS("大码-女士短裙"), PLUS_SIZE_WOMENS_TOPS("大码-女上装"), PLUS_SIZE_DRESSES("大码-连衣裙"),WOMENS_CEREMONIAL_DRESS("女式礼服"), WOMENS_EROTIC_CLOTHING("情趣服装"),MENS_SHOES("男鞋"),WOMENS_SHOES("女鞋"),MENS_BOOTS("男靴"),WOMENS_BOOTS("女靴"),MENS_SPORTS_SHOES("男运动鞋"),WOMANS_SPORTS_SHOES("女运动鞋"),MENS_TOPS("男上装"),MENS_BOTTOMS("男下装"),MENS_OUTERWEAR("男士外套"),MENS_SUIT("男西装"),WOMENS_UNDERWEAR("女式内裤"),WOMENS_BRA("文胸"),WOMENS_ROBE("女式睡袍"),WOMENS_SOCKS("女式袜子"),WOMENS_UNDERWEAR_BODYSUITS("女式紧身衣"),WOMENS_UNDERWEAR_JUMPSUITS("女式连体裤"),WOMENS_UNDERWEAR_TOP("女内衣上装"),WOMENS_UNDERWEAR_BUTTOM("女内衣下装"),MENS_UNDERWEAR("男式内裤"),MENS_ROBE("男式睡袍"),MENS_SOCKS("男式袜子"),MENS_UNDERWEAR_BODYSUITS("男式紧身衣"),MENS_UNDERWEAR_JUMPSUITS("男式连体裤"),MENS_UNDERWEAR_TOP("男内衣上装"),MENS_UNDERWEAR_BUTTOM("男内衣下装"),CHILDRENS_SHOES("童鞋"); |
| `sizeGroup` | String | no | 尺码分组，鞋类尺码模版使用, standard(常规码),onesize(均码),standarddual(常规双码),cnsize(中国码),cnsizedual(中国双码) |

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
| `result.error_msg` | String | no | 错误信息 |
| `result.sizechart_d_t_o_list` | Object[] | no | 尺码标模版列表 |
| `result.sizechart_d_t_o_list.sub_type` | String | no | 尺码模版子模版类型，WOMENS_BOTTOMS("女式下装"), WOMENS_SWIMWEAR("女式泳装"), WOMENS_OUTERWEAR("女士外套"), WOMENS_JUMPSUITS("女士连体裤"), WOMENS_BODAYSUITS("女士紧身衣"), WOMENS_SKIRTS("女士短裙"), WOMENS_TOPS("女上装"), DRESSES("连衣裙"), PLUS_SIZE_WOMENS_BOTTOMS("大码-女式下装"), PLUS_SIZE_WOMENS_SWIMWEAR("大码-女式泳装"), PLUS_SIZE_WOMENS_OUTERWAER("大码-女士外套"), PLUS_SIZE_WOMENS_JUMPSUITS("大码-女士连体裤"), PLUS_SIZE_WOMENS_BODAYSUITS("大码-女士紧身衣"), PLUS_SIZE_WOMENS_SKIRTS("大码-女士短裙"), PLUS_SIZE_WOMENS_TOPS("大码-女上装"), PLUS_SIZE_DRESSES("大码-连衣裙"),WOMENS_CEREMONIAL_DRESS("女式礼服"), WOMENS_EROTIC_CLOTHING("情趣服装"),MENS_SHOES("男鞋"),WOMENS_SHOES("女鞋"),MENS_BOOTS("男靴"),WOMENS_BOOTS("女靴"),MENS_SPORTS_SHOES("男运动鞋"),WOMANS_SPORTS_SHOES("女运动鞋"),MENS_TOPS("男上装"),MENS_BOTTOMS("男下装"),MENS_OUTERWEAR("男士外套"),MENS_SUIT("男西装"),WOMENS_UNDERWEAR("女式内裤"),WOMENS_BRA("文胸"),WOMENS_ROBE("女式睡袍"),WOMENS_SOCKS("女式袜子"),WOMENS_UNDERWEAR_BODYSUITS("女式紧身衣"),WOMENS_UNDERWEAR_JUMPSUITS("女式连体裤"),WOMENS_UNDERWEAR_TOP("女内衣上装"),WOMENS_UNDERWEAR_BUTTOM("女内衣下装"),MENS_UNDERWEAR("男式内裤"),MENS_ROBE("男式睡袍"),MENS_SOCKS("男式袜子"),MENS_UNDERWEAR_BODYSUITS("男式紧身衣"),MENS_UNDERWEAR_JUMPSUITS("男式连体裤"),MENS_UNDERWEAR_TOP("男内衣上装"),MENS_UNDERWEAR_BUTTOM("男内衣下装"),CHILDRENS_SHOES("童鞋"); |
| `result.sizechart_d_t_o_list.is_new` | Boolean | no | 是否是新版尺码模版 |
| `result.sizechart_d_t_o_list.is_default` | Boolean | no | 是否是系统自带的尺码模版，true表示是系统自带的，false表示用户自定义. |
| `result.sizechart_d_t_o_list.model_name` | String | no | 尺码模版的适用类型 |
| `result.sizechart_d_t_o_list.name` | String | no | 尺码模版的名称 |
| `result.sizechart_d_t_o_list.sizechart_id` | Number | no | 尺码模版ID |
| `result.sizechart_d_t_o_list.size_group` | String | no | 尺码分组 |
| `result.success` | Boolean | no | 调用方法成功标识，true/false分别代表成功和失败 |
| `result.error_code` | Number | no | 错误代码 |
| `result.error_message` | String | no | 系统异常信息 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.postproduct.redefining.getsizechartinfobytype' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051557493' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'type=clothings' \\
-d 'subType=WOMENS_BOTTOMS' \\
-d 'sizeGroup=standard' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.postproduct.redefining.getsizechartinfobytype')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('type', 'clothings')
request.add_api_param('subType', 'WOMENS_BOTTOMS')
request.add_api_param('sizeGroup', 'standard')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "error_msg": "0",
 "sizechart_d_t_o_list": [
 {
 "size_group": "standard",
 "model_name": "裤子",
 "sizechart_id": "6135006",
 "sub_type": "WOMENS_BOTTOMS",
 "is_new": "true",
 "name": "牛仔裤尺码表",
 "is_default": "false"
 }
 ],
 "success": "true",
 "error_code": "16009999"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
