# POP Logistic Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9515
- **Section**: Open Platform / Overseas Developers / Solution
- **docId**: 9515
- **Author**: 万历
- **Last modified**: 2026-09-10 11:22:25
- **Views**: 19946

---

## Overview

This solution describes how ISV Partners integrate with the **AE Local (overseas hosting) logistics and shipping APIs** to enable merchants to declare shipment for overseas-hosted orders on AliExpress. The logistics integration sits downstream of order creation and upstream of delivery tracking: once a merchant receives an AE Local order, the Partner system must query available shipping lines, choose the correct shipping mode (offline or online), declare shipment, and manage packages and unreachable-parcel preferences throughout the fulfillment lifecycle.

> **Core APIs involved:** `aliexpress.asf.local.supply.shipping.service.get`, `aliexpress.asf.local.supply.batch.declareship`, `aliexpress.asf.local.supply.declareship.modify`, `aliexpress.asf.local.supply.sub.declareship`, `aliexpress.asf.local.supply.split.quantity.rts.pack`, `aliexpress.asf.local.supply.platform.logistics.rts`, `aliexpress.asf.local.supply.platform.logistics.document.query`, `aliexpress.asf.local.supply.platform.logistics.repack`, `aliexpress.asf.local.supply.seller.address.get`, `aliexpress.asf.fulfillment.package.query`, `aliexpress.asf.local.unreachable.preference.update`, `aliexpress.asf.local.unreachable.preference.query`

## Scope of Application

Dimension| Scope  
---|---  
Account type| AE Local (overseas hosting) merchants and their authorized ISV Partners  
Countries/Regions| Overseas hosting markets; online shipping (platform logistics) supports the United States, Mexico, Poland, and cross-border overseas custody  
Business model| Overseas hosting (AE Local) order fulfillment and shipment declaration  
Product type| General merchandise eligible for AE Local fulfillment  
Not applicable| Cross-border (CB) business not covered by overseas hosting; non-AE Local orders  
  
## Prerequisites

No.| Prerequisite| Verification Method  
---|---|---  
1| The merchant has enrolled in the AE Local overseas hosting program| Confirm merchant enrollment status through business onboarding records  
2| The Partner application is authorized by the merchant to access logistics APIs| Verify OAuth authorization for the target seller account  
3| Valid transaction order and sub-order IDs are available| Call `aliexpress.asf.local.supply.shipping.service.get` with the order IDs; a successful response confirms the order is accessible  
4| For online shipping: merchant has maintained pickup and return addresses on the platform| Call `aliexpress.asf.local.supply.seller.address.get` to verify address availability  
5| For offline shipping: merchant has obtained a valid tracking number from a carrier| Validate the tracking number format before calling the declare-shipment API  
  
## Business Process

### Business Process Overview

### State Machine Description

The following table summarizes the key package states observable via `aliexpress.asf.fulfillment.package.query`:

Status| Meaning| Can Transition To| Trigger  
---|---|---|---  
Pending shipment arrangement| Package created via RTS packing, awaiting waybill assignment| Waybill assigned / Cancelled| RTS packing call succeeds; cancellation via repack API before waybill assignment  
Waybill assigned| Platform has assigned a tracking number to the package| Shipped (RTS declared)| Call `aliexpress.asf.local.supply.platform.logistics.rts`  
Shipment declared| Shipment has been declared for the order| In transit / Delivered| Successful RTS declaration or offline declaration  
Waybill assign failed| Waybill number assignment failed| Retry packing| Check `waybillAssignFailedReason` field and retry  
  
> **Note:** Once a waybill number has been assigned to a platform-logistics package, the package can no longer be cancelled.

## API Call Chain Orchestration

> ⭐ This module is the core orchestration of the AE Local logistics integration. Partners must follow the branching logic below based on the `deliveryMode` returned by the shipping-line query.

### Main Flow Call Chain

  * **Step 1** : [aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST) — Input: `tradeOrderId`, `tradeOrderItemIdList`, `sellerId`. Output: `shipmentProviderDTOList` containing `shipmentProviderCode` and `deliveryMode`. This is a **mandatory** entry point; the `deliveryMode` value determines the subsequent branch.


  * **Step 2a (Offline / DBS)** : [aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST) — Input: `tradeOrderId`, `tradeOrderItemIdList`, `trackingNumber`, `shippingServiceCode` (from Step 1's `shipmentProviderCode`), optionally `carrierCode`. Output: `successPackageInfoList` / `failPackageInfoList`. **Mandatory** when using offline shipping mode.


  * **Step 2a-alt (Offline with sub-order split)** : [aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST) — Input: `tradeOrderId`, `subTradeOrderList` (with `sendType` = all/part, `shipmentList` containing `serviceName` and `logisticsNo`). Supports splitting sub-orders across multiple packages.


  * **Step 3a (Offline modification)** : [aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST) — Input: original `trackingNumber`, `modifyTrackingNumber`, `modifyShippingServiceCode`. Maximum 2 modifications within 10 natural days. **Mandatory** integration for offline mode.


  * **Step 2b (Online / Platform logistics)** : [aliexpress.asf.local.supply.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get&methodType=GET/POST) — Input: `addressType` (pickup/refund). Output: `pickupSellerAddressList` with `addressId` needed for packing.


  * **Step 3b (Online packing)** : [aliexpress.asf.local.supply.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack&methodType=GET/POST) — Input: `tradeOrderId`, `addressId`, `tradeOrderItemSupportItemDTOS` (sub-order ID + quantity), `sendOption` (DOOR_PICKUP / SELF_SEND). Output: `trackingNumber`, `fulfillmentPackageId`. Only platform logistics routes are supported.


  * **Step 4b (Waybill printing)** : [aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST) — Input: `documentType` = WAY_BILL, `packageId` (from Step 3b's `fulfillmentPackageId`). Output: `bytes` (PDF content for waybill printing). **Mandatory** for online mode.


  * **Step 5b (RTS declaration)** : [aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST) — Input: `tradeOrderId`, `packageId` or `trackingNumber`. Output: success confirmation. **Mandatory** for online mode.


  * **Step 6 (Optional – cancel package)** : [aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST) — Input: `tradeOrderId`, `packageId` or `trackingNumber`. Only valid **before** waybill number assignment.


  * **Step 7 (Optional – package inquiry)** : [aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST) — Input: time range (`createStartTime`, `createEndTime`), pagination. Output: package list with tracking numbers, providers, and status. Max 90 days of data, max 50 packages per query.


  * **Step 8 (Optional – unreachable preference)** : [aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST) / [aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST) — Set or query the handling method (DESTROY / UNREACHABLE_RETURN) for parcels that cannot be delivered to the destination country.



### Scenario Branches

Scenario| Description| Key Field Differences  
---|---|---  
Offline shipping (DBS)| Merchant uses own carrier; declares shipment with a self-obtained tracking number| `deliveryMode` = DBS; requires `trackingNumber` and `shippingServiceCode` in declaration; modification allowed up to 2 times within 10 days  
Online shipping (ONLINE / Platform logistics)| Platform assigns waybill and arranges pickup/delivery| `deliveryMode` = ONLINE; requires `addressId`, packing via RTS, waybill printing, then RTS declaration; supports US, Mexico, Poland, cross-border overseas custody  
Sub-order split shipment| Merchant ships sub-orders in separate packages| Uses `aliexpress.asf.local.supply.sub.declareship` with `sendType` = part; each sub-order line has its own `shipmentList`  
Unreachable parcel handling| Parcel cannot be delivered to destination| `dealType` = DESTROY or UNREACHABLE_RETURN; return requires `returnAmount` and `returnAmountCurrency`  
  
## Business Rules

### Core Business Rules

Rule Item| Rule Description| Consequence of Violation  
---|---|---  
Shipping line query is mandatory| Always call `aliexpress.asf.local.supply.shipping.service.get` before declaring shipment to obtain valid line codes| Declaration will fail if an invalid or unavailable line code is used  
deliveryMode determines shipping path| DBS lines support offline shipping only; ONLINE lines support online shipping only| Using the wrong shipping mode for a line type will result in API rejection  
Offline modification limit| Modifications to an offline shipment declaration are limited to **2 times within 10 natural days**|  Exceeding the limit causes the modify API to return an error  
Online packing supports platform logistics only| The RTS packing interface only works with platform logistics routes| Non-platform routes cannot be packed via this interface  
Package cancellation restriction| Once a waybill number is assigned to a platform-logistics package, it **cannot be cancelled**|  Repack API will return an error after waybill assignment  
Package query time range| `aliexpress.asf.fulfillment.package.query` supports up to 90 days of data and a maximum of 50 packages per request| Exceeding limits returns an error or truncated results  
carrierCode requirement| `carrierCode` is required when using the Seller Shipping route| Missing carrierCode causes declaration failure for Seller Shipping lines  
Unreachable return threshold| When `dealType` = UNREACHABLE_RETURN, `returnAmount` and `returnAmountCurrency` are mandatory| API returns a parameter error if threshold fields are missing  
  
### Key Enumeration Value Rules

Enum Value| Meaning| Business Handling Difference| Affects Branch?  
---|---|---|---  
deliveryMode = DBS| Offline shipping line| Merchant obtains tracking number externally; uses batch.declareship or sub.declareship| Yes – routes to offline flow  
deliveryMode = ONLINE| Online platform-logistics line| Platform assigns waybill; uses RTS pack → document query → RTS declaration| Yes – routes to online flow  
sendOption = DOOR_PICKUP| Door-to-door collection by logistics provider| Carrier picks up parcel from merchant address| No  
sendOption = SELF_SEND| Merchant self-delivers to collection point| Merchant drops off parcel at designated location| No  
sendType = all| Ship all items of a sub-order in one package| Single shipment entry per sub-order| No  
sendType = part| Partial shipment of a sub-order| Multiple shipment entries allowed per sub-order| Yes – enables split shipment  
dealType = DESTROY| Destroy unreachable parcel| No return logistics arranged| No  
dealType = UNREACHABLE_RETURN| Return unreachable parcel to merchant| Requires return threshold amount and currency| No  
documentType = WAY_BILL| Print waybill document| Currently the only supported document type for printing| No  
addressType = pickup| Collection/pickup address| Used as `addressId` in RTS packing| No  
addressType = refund| Return address| Used as `refundAddressId` in RTS packing (optional)| No  
  
### Key Field Rules

  * **shippingServiceCode / serviceName** : Must be populated with the `shipmentProviderCode` value returned by `aliexpress.asf.local.supply.shipping.service.get`. Do not hardcode line codes.


  * **addressId** : Must be obtained from `aliexpress.asf.local.supply.seller.address.get` (addressType = pickup). The pickup address determines where the logistics provider collects the parcel.


  * **packageId vs trackingNumber** : For RTS declaration and waybill query, either identifier can be used. The `fulfillmentPackageId` returned by the packing interface is the recommended identifier.


  * **createStartTime / createEndTime** : 13-digit timestamps. Both must be provided together if a time filter is used.



## Special Scenarios and Exception Handling

### Offline Declaration Failure

  * **Scenario description:** The batch declare-shipment API returns partial or complete failure in `failPackageInfoList`.


  * **Handling:**


  * Check `errorCode` and `errorMsg` for each failed order in `failPackageInfoList`.


  * Verify that `shippingServiceCode` matches a valid line returned by the shipping-line query.


  * Verify the tracking number format is valid for the selected carrier.


  * Retry after correcting input parameters.



### Modify Declaration Exceeds Limit

  * **Scenario description:** Merchant attempts to modify an offline shipment declaration more than 2 times or after 10 natural days.


  * **Handling:**


  * The API will return an error. Inform the merchant that the modification limit has been reached.


  * If the shipment information is incorrect beyond the limit, the merchant should contact platform support for manual resolution.



### Waybill Assignment Failure

  * **Scenario description:** After RTS packing, the package status shows waybill assignment failure.


  * **Handling:**


  * Query the package via `aliexpress.asf.fulfillment.package.query` and check the `waybillAssignFailedReason` field.


  * Cancel the failed package using `aliexpress.asf.local.supply.platform.logistics.repack` (cancellation is possible because no waybill was assigned).


  * Re-attempt packing with corrected parameters.



### Cancelling a Package After Waybill Assignment

  * **Scenario description:** Merchant requests cancellation of an online-shipping package after the waybill number has been assigned.


  * **Handling:**


  * The repack API will reject the request. Cancellation is not permitted at this stage.


  * Advise the merchant to proceed with the shipment or contact platform support for exceptional handling.



### Unreachable Parcel with Return Preference

  * **Scenario description:** A parcel cannot be delivered to the destination country and the merchant has set UNREACHABLE_RETURN as the handling method.


  * **Handling:**


  * Ensure `returnAmount` and `returnAmountCurrency` were set when configuring the preference.


  * If the parcel value is below the return threshold, the platform may apply the destroy policy instead.


  * Query current preferences via `aliexpress.asf.local.unreachable.preference.query` to verify configuration.



## Related API Index

API Name| Request Method| Brief Purpose  
---|---|---  
[aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)| GET/POST| **Query available shipping lines for an order (mandatory entry point)**  
[ aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST)| GET/POST| **Offline batch shipment declaration (mandatory for offline mode)**  
[ aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST)| GET/POST| **Modify offline shipment declaration (mandatory for offline mode)**  
[ aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST)| GET/POST| Declare shipment with sub-order splitting support  
[aliexpress.asf.local.supply.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get&methodType=GET/POST)| GET/POST| Query merchant pickup and return addresses  
[aliexpress.asf.local.supply.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack&methodType=GET/POST)| GET/POST| **Online RTS packing with sub-order quantity selection**  
[ aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST)| GET/POST| **Online RTS shipment declaration (mandatory for online mode)**  
[ aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST)| GET/POST| **Query and print waybill documents (mandatory for online mode)**  
[ aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST)| GET/POST| Cancel an online-shipping package before waybill assignment  
[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)| GET/POST| Query package information (tracking numbers, providers, status)  
[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)| GET/POST| Set unreachable-parcel handling preference by country  
[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)| GET/POST| Query configured unreachable-parcel handling preferences

---

## 中文原文

## 概述

本方案面向 AE Local（海外托管）业务场景下的物流发货集成，帮助 Partner（ISV）完成从查询可用物流线路、线下/线上发货声明、运单打印到包裹管理的全链路对接。海外托管模式下，商家将商品存放在海外仓或本地仓，由平台或商家自行完成本地配送，本方案覆盖物流履约环节中发货操作的核心 API 调用流程。上游为订单履约（订单已创建并待发货），下游为物流轨迹跟踪与妥投确认。

> **涉及的核心API：** `aliexpress.asf.local.supply.shipping.service.get`、`aliexpress.asf.local.supply.batch.declareship`、`aliexpress.asf.local.supply.declareship.modify`、`aliexpress.asf.local.supply.sub.declareship`、`aliexpress.asf.local.supply.split.quantity.rts.pack`、`aliexpress.asf.local.supply.platform.logistics.rts`、`aliexpress.asf.local.supply.platform.logistics.document.query`、`aliexpress.asf.local.supply.platform.logistics.repack`、`aliexpress.asf.local.supply.seller.address.get`、`aliexpress.asf.fulfillment.package.query`、`aliexpress.asf.local.unreachable.preference.update`、`aliexpress.asf.local.unreachable.preference.query`

## 适用范围

维度| 适用范围  
---|---  
账号类型| 海外托管商家（通过 Partner/ISV 系统对接）  
国家/地区| 线上发货支持：美国、墨西哥、波兰、跨境海外托管；线下发货视线路配置而定  
业务模式| 海外托管（AE Local），含线下发货（DBS）与线上发货（ONLINE）两种模式  
商品类型| 适用于海外托管模式下的常规实物商品  
不适用| 跨境（CB）直发业务、非海外托管订单  
  
## 前置条件

序号| 前置条件| 验证方式  
---|---|---  
1| 商家已开通海外托管业务并存在待发货订单| 通过订单查询接口确认订单状态为待发货  
2| 商家已维护揽收地址和退货地址（线上发货必须）| 调用 `aliexpress.asf.local.supply.seller.address.get` 验证地址列表非空  
3| 已获取有效的 sellerId| 通过商家授权信息获取  
4| 已获取订单主单号（tradeOrderId）及子单号列表（tradeOrderItemIdList）| 通过订单查询接口获取  
5| 应用已获得物流相关 API 的调用权限| 在开放平台控制台确认 API 权限已开通  
  
## 业务流程

### 业务流程总览图

### 状态机说明

状态码| 含义| 可流转至| 触发方式  
---|---|---|---  
待发货| 订单已创建，等待商家发货| 已发货（线下声明/线上RTS）| 调用线下声明发货或线上RTS发货接口  
已打包（线上）| 线上发货模式已完成打包，等待声明发货| 已发货 / 已取消| 调用 RTS 打包接口后，声明发货或取消包裹  
已发货| 发货声明成功| 运输中 / 已妥投| 调用声明发货接口成功  
已取消（线上包裹）| 线上包裹在分配运单号前被取消| 可重新打包| 调用取消包裹接口  
  
## API调用链编排

> ⭐ 此模块为核心编排，描述海外托管物流发货场景中各 API 的调用顺序与数据流转关系。根据查询线路接口返回的 `deliveryMode` 字段值（DBS 或 ONLINE），分别进入线下发货或线上发货分支。

### 主流程调用链

  * **步骤1** ：[aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST) — 传入 tradeOrderId、tradeOrderItemIdList、sellerId，返回该订单可用的物流线路列表，包含线路代码（shipmentProviderCode）和线路类型（deliveryMode）。此接口为**强制接入接口** ，后续所有发货操作均依赖此接口返回的线路信息。


  * **步骤2（线下分支）** ：[aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST) — 当 deliveryMode=DBS 时，使用步骤1返回的 shipmentProviderCode 作为 shippingServiceCode 入参，连同运单号（trackingNumber）批量声明发货。


  * **步骤2.1（线下修改）** ：[aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST) — 如需修改已声明的运单号或线路，调用此接口，10个自然日内最多修改2次。


  * **步骤2.2（线下拆分发货）** ：[aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST) — 支持将子订单拆分后分别声明发货，使用步骤1返回的线路代码作为 serviceName 入参。


  * **步骤3（线上分支）** ：[aliexpress.asf.local.supply.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get&methodType=GET/POST) — 当 deliveryMode=ONLINE 时，先查询商家揽收地址（addressType=pickup）和退货地址（addressType=refund），获取 addressId。


  * **步骤4（线上打包）** ：[aliexpress.asf.local.supply.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack&methodType=GET/POST) — 传入 addressId、tradeOrderId、子订单及数量信息，执行线上打包，返回 trackingNumber 和 fulfillmentPackageId。


  * **步骤5（线上打印面单）** ：[aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST) — 传入 packageId（即步骤4返回的 fulfillmentPackageId）和 documentType=WAY_BILL，获取运单面单数据用于打印贴标。


  * **步骤6（线上声明发货）** ：[aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST) — 基于 packageId 或 trackingNumber 对已打包包裹声明发货。此接口为**强制接入接口** 。


  * **步骤7（可选-取消包裹）** ：[aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST) — 仅在运单号未分配前可取消线上打包的包裹。


  * **步骤8（可选-查询包裹）** ：[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST) — 查询包裹的运单号、承运商、状态等信息，支持最多90天数据、单次最多50条。


  * **步骤9（可选-不可达偏好设置）** ：[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST) — 按国家设置包裹不可达时的处理方式（销毁/退回）。


  * **步骤10（可选-不可达偏好查询）** ：[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST) — 查询当前商家已设置的不可达偏好。



### 场景分支

场景| 说明| 特征字段差异  
---|---|---  
线下发货（DBS）| 商家自行联系物流商发货，通过声明发货接口将运单号回传平台| deliveryMode=DBS；使用 batch.declareship 或 sub.declareship  
线上发货（ONLINE）| 使用平台物流线路，由平台分配运单号并安排揽收| deliveryMode=ONLINE；使用 rts.pack → document.query → rts 链路  
子订单拆分发货| 同一主单下不同子订单使用不同包裹/线路分别发货| 使用 sub.declareship，sendType=part  
Seller Shipping 线路| 使用商家自配送线路| carrierCode 为必填参数  
  
## 业务规则

### 核心业务规则

规则项| 规则说明| 违反后果  
---|---|---  
线路查询前置| 发货前必须先调用 `aliexpress.asf.local.supply.shipping.service.get` 查询可用线路| 无法获取正确的 shippingServiceCode，导致发货声明失败  
线路类型匹配| DBS 线路仅支持线下发货，ONLINE 线路仅支持线上发货，不可混用| 调用错误模式的发货接口将返回错误  
修改次数限制| 线下发货声明修改最多2次，且须在10个自然日内完成| 超出限制后修改接口返回失败  
线上打包仅支持平台线路| 线上发货模式仅支持平台物流线路打包| 使用非平台线路将无法打包  
取消包裹时机| 线上包裹一旦分配运单号后不可取消| 调用 repack 接口返回失败  
包裹查询限制| 单次最多查询50条包裹，时间跨度最多90天| 超出范围返回错误或数据不完整  
不可达偏好-退回| 处理方式选择退回（UNREACHABLE_RETURN）时，必须传入退回门槛金额及币种| 缺少必填字段导致设置失败  
Seller Shipping 线路| 使用 Seller Shipping 线路时，carrierCode 为必填| 缺少 carrierCode 导致发货声明失败  
  
### 关键枚举值业务规则表

枚举值| 含义| 业务处理差异| 是否影响分支  
---|---|---|---  
deliveryMode=DBS| 线下发货线路| 使用线下声明发货接口（batch.declareship / sub.declareship）| 是，进入线下发货分支  
deliveryMode=ONLINE| 线上发货线路| 使用线上打包及声明发货接口（rts.pack / rts）| 是，进入线上发货分支  
sendType=all| 子订单全部发货| 该子订单所有数量一次性发出| 是，影响拆分发货逻辑  
sendType=part| 子订单部分发货| 该子订单部分数量发出，剩余后续发货| 是，影响拆分发货逻辑  
sendOption=DOOR_PICKUP| 上门揽收| 物流商上门取件| 否  
sendOption=SELF_SEND| 商家自送| 商家自行送至揽收点| 否  
dealType=DESTROY| 不可达销毁| 包裹不可达时直接销毁| 否  
dealType=UNREACHABLE_RETURN| 不可达退回| 包裹不可达时退回，须设置退回门槛金额| 否  
documentType=WAY_BILL| 运单面单| 当前仅支持此类型打印| 否  
  
### 关键字段规则

字段| 来源| 填写规则  
---|---|---  
shippingServiceCode（线下声明发货）| `shipping.service.get` 返回的 shipmentProviderCode| 必须与查询结果一致，不可自行填写  
serviceName（子订单拆分发货）| `shipping.service.get` 返回的 shipmentProviderCode| 必须与查询结果一致  
addressId（线上打包）| `seller.address.get` 返回的揽收地址 addressId| 必须为有效揽收地址  
refundAddressId（线上打包）| `seller.address.get` 返回的退货地址 addressId| 选填，建议填写  
packageId（线上声明发货/打印面单）| `rts.pack` 返回的 fulfillmentPackageId| 与 trackingNumber 二选一传入  
carrierCode| `shipping.service.get` 返回的 carrierCode| 使用 Seller Shipping 线路或虚拟线路时必填  
  
## 特殊场景与异常处理

### 子订单拆分发货

**场景描述：** 同一主订单下包含多个子订单，商家需要分多个包裹、使用不同线路分别发货。

**处理要点：**

  * 使用 `aliexpress.asf.local.supply.sub.declareship` 接口


  * 每个子订单通过 `subTradeOrderList` 传入，指定 `tradeOrderLineId`


  * `sendType` 设为 `part` 表示部分发货，设为 `all` 表示全部发货


  * 每个子订单可包含多个 `shipmentList` 条目，对应多个包裹


  * 线路代码（serviceName）须来自 `shipping.service.get` 接口返回值



子订单拆分发货请求示例

### 线上包裹取消后重新打包

**场景描述：** 商家在线上发货模式打包后发现信息有误，需在运单号分配前取消包裹并重新打包。

**处理要点：**

  * 仅在运单号**未分配** 时可调用 `aliexpress.asf.local.supply.platform.logistics.repack` 取消


  * 取消成功后，可重新调用 `rts.pack` 进行打包


  * 若运单号已分配，则无法取消，需联系平台处理



### 线下发货声明失败处理

**场景描述：** 批量声明发货时部分订单失败。

**处理要点：**

  * 响应中 `failPackageInfoList` 包含失败订单的 errorCode 和 errorMsg


  * 常见失败原因：线路代码错误、运单号格式不符、重复声明


  * 根据 errorCode 修正参数后重新调用


  * `successPackageInfoList` 中的订单已声明成功，无需重复提交



### 不可达偏好设置

**场景描述：** 商家需按国家设置包裹无法送达时的处理方式。

**处理要点：**

  * 调用 `aliexpress.asf.local.unreachable.preference.update` 按 countryCode 设置


  * `dealType=DESTROY`：包裹不可达时销毁，无需额外参数


  * `dealType=UNREACHABLE_RETURN`：包裹不可达时退回，**必须** 传入 `returnAmount`（退回门槛金额）和 `returnAmountCurrency`（币种）


  * 可通过 `aliexpress.asf.local.unreachable.preference.query` 查询已设置偏好；不传 countryCode 则返回全部国家的设置



## 相关API索引

接口名称| 请求方法| 简要用途  
---|---|---  
[aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)| GET/POST| **查询订单可用物流线路（强制接入）**  
[ aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST)| GET/POST| **线下批量声明发货（线下模式强制接入）**  
[ aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST)| GET/POST| 修改线下发货声明（运单号/线路）  
[aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST)| GET/POST| 子订单拆分声明发货  
[aliexpress.asf.local.supply.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.split.quantity.rts.pack&methodType=GET/POST)| GET/POST| 线上发货 RTS 打包  
[aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST)| GET/POST| **线上发货声明（线上模式强制接入）**  
[ aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST)| GET/POST| **查询/打印运单面单（线上模式强制接入）**  
[ aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST)| GET/POST| 取消线上已打包包裹  
[aliexpress.asf.local.supply.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.seller.address.get&methodType=GET/POST)| GET/POST| 查询商家揽收/退货地址  
[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)| GET/POST| 查询包裹信息（运单号、承运商、状态）  
[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)| GET/POST| 设置不可达偏好（销毁/退回）  
[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)| GET/POST| 查询不可达偏好设置  
  
## 测试流程

步骤| 测试动作| 验证方式  
---|---|---  
1| 调用 `aliexpress.asf.local.supply.shipping.service.get` 查询测试订单可用线路| 确认返回 shipmentProviderDTOList 非空，记录 deliveryMode 值  
2（线下）| 使用返回的 DBS 线路代码调用 `aliexpress.asf.local.supply.batch.declareship` 声明发货| 确认 successPackageInfoList 包含对应订单号  
3（线下）| 调用 `aliexpress.asf.local.supply.declareship.modify` 修改运单号| 确认返回 success=true 且新运单号生效  
4（线下）| 调用 `aliexpress.asf.local.supply.sub.declareship` 测试子订单拆分发货| 确认各子订单独立发货成功  
5（线上）| 调用 `aliexpress.asf.local.supply.seller.address.get` 获取地址| 确认 pickupSellerAddressList 非空，记录 addressId  
6（线上）| 调用 `aliexpress.asf.local.supply.split.quantity.rts.pack` 打包| 确认返回 trackingNumber 和 fulfillmentPackageId  
7（线上）| 调用 `aliexpress.asf.local.supply.platform.logistics.document.query` 查询面单| 确认返回 bytes 数据非空  
8（线上）| 调用 `aliexpress.asf.local.supply.platform.logistics.rts` 声明发货| 确认返回 success=true  
9（线上）| 在运单号分配前调用 `aliexpress.asf.local.supply.platform.logistics.repack` 取消包裹| 确认取消成功后可重新打包  
10| 调用 `aliexpress.asf.fulfillment.package.query` 查询包裹状态| 确认包裹信息与发货操作一致  
11| 调用 `aliexpress.asf.local.unreachable.preference.update` 设置不可达偏好| 调用 `aliexpress.asf.local.unreachable.preference.query` 验证设置生效  
  
> **注意：** 测试时请使用沙箱/预发环境，线上发货模式需确认测试国家在支持范围内（美国、墨西哥、波兰、跨境海外托管）。线下声明发货修改接口有次数限制（10天内最多2次），测试时请注意不要耗尽修改次数。

## FAQ

**Q：如何判断一个订单应该使用线下发货还是线上发货？**

A：调用 `aliexpress.asf.local.supply.shipping.service.get` 查询可用线路，根据返回的 `deliveryMode` 字段判断：值为 `DBS` 表示仅支持线下发货，值为 `ONLINE` 表示仅支持线上发货。

**Q：线下发货声明后可以修改几次运单号？**

A：最多可修改2次，且必须在首次声明发货后10个自然日内完成。超出次数或时间限制后，修改接口将返回失败。

**Q：线上发货模式支持哪些国家？**

A：当前线上发货支持美国、墨西哥、波兰及跨境海外托管场景。

**Q：线上打包后发现信息填错了，能否取消？**

A：可以，但前提是运单号尚未分配。调用 `aliexpress.asf.local.supply.platform.logistics.repack` 取消包裹后，可重新打包。若运单号已分配，则无法通过接口取消。

**Q：使用 Seller Shipping 线路时有什么特殊要求？**

A：使用 Seller Shipping 线路时，`carrierCode`（承运商代码）为必填参数，需从 `shipping.service.get` 返回的 `carrierInfoDTOList` 中获取。

**Q：不可达偏好设置为退回时，需要传哪些额外参数？**

A：当 `dealType=UNREACHABLE_RETURN` 时，必须同时传入 `returnAmount`（退回门槛金额）和 `returnAmountCurrency`（金额币种），否则设置将失败。

**Q：包裹查询接口的时间和数量限制是什么？**

A：`aliexpress.asf.fulfillment.package.query` 支持查询最多90天的数据，单次最多返回50条包裹记录。若传入时间参数，起始时间和结束时间必须同时提供。

## 附录：完整请求/响应示例

### 场景一：查询可用物流线路

**场景描述：** 商家对某待发货订单查询可用的物流线路列表。

请求示例

响应示例

### 场景二：线下批量声明发货

**场景描述：** 商家使用 DBS 线路，自行联系物流商获取运单号后，批量声明发货。

**关键差异点：**

  * 使用 `shipping.service.get` 返回的 DBS 线路代码作为 `shippingServiceCode`


  * 运单号由商家自行从物流商获取



请求示例

响应示例

### 场景三：线上发货完整流程（打包→打印面单→声明发货）

**场景描述：** 商家使用 ONLINE 平台物流线路，完成打包、获取面单、声明发货全流程。

**关键差异点：**

  * 需先查询商家地址获取 addressId


  * 打包后由平台分配运单号


  * 面单通过 document.query 接口获取



RTS打包请求示例

RTS打包响应示例

查询面单请求示例

查询面单响应示例

RTS声明发货请求示例

RTS声明发货响应示例

### 场景四：设置不可达偏好（退回模式）

**场景描述：** 商家为美国设置包裹不可达时退回处理，设定退回门槛金额。

**关键差异点：**

  * ` dealType=UNREACHABLE_RETURN` 时必须传入退回门槛金额和币种



请求示例

响应示例
