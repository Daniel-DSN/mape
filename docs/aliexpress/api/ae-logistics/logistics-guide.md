# Logistics Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9806
- **Section**: AE-Logistics
- **docId**: 9806
- **Author**: 万历
- **Last modified**: 2026-09-17 17:53:23
- **Views**: 17020

---

## Overview

This solution describes how external Partners integrate with the AliExpress Local (AE Local) platform logistics OpenAPI to complete the end-to-end shipping workflow — from querying available logistics services and merchant addresses, through packaging and ready-to-ship (RTS) declaration, to waybill retrieval and package tracking. It covers both the **Platform Logistics mode** (where Cainiao 4PL handles collection and delivery) and the **DBS (Delivery by Seller) mode** (where the merchant arranges shipment independently). This guide sits at the fulfillment stage of the order lifecycle, downstream of order creation and upstream of delivery confirmation.

> **Core APIs involved:** `aliexpress.asf.package.shipping.service.get`, `aliexpress.asf.order.shipping.service.get`, `aliexpress.asf.seller.address.get`, `aliexpress.asf.local2local.split.quantity.rts.pack`, `aliexpress.asf.platform.logistics.rts`, `aliexpress.asf.platform.logistics.document.query`, `aliexpress.asf.platform.logistics.repack`, `aliexpress.asf.dbs.declareship`, `aliexpress.asf.local2local.sub.declareship`, `aliexpress.asf.dbs.declare.ship.modify`, `aliexpress.asf.local2local.self.pickup.declareship`, `aliexpress.asf.fulfillment.package.query`, `aliexpress.asf.local.unreachable.preference.update`, `aliexpress.asf.local.unreachable.preference.query`

## Applicable Scope

Dimension| Applicable Scope  
---|---  
Account Type| AE Local (overseas hosted) seller accounts with logistics service enabled  
Country/Region| Countries where AE Local platform logistics is available; Pick-up Order Packaging is limited to Saudi Arabia  
Business Mode| Platform Logistics mode (Cainiao 4PL collection) and DBS mode (seller self-shipment)  
Product Type| Standard parcels eligible for AE Local fulfillment  
Not Applicable| Cross-border (CB) logistics scenarios; non-AE-Local orders  
  
## Prerequisites

No.| Prerequisite| Verification Method  
---|---|---  
1| Partner has obtained valid API credentials (App Key / App Secret) for AE Local Open Platform| Call any `aliexpress.asf.*` API and verify authentication response  
2| Seller account is registered and activated for AE Local logistics services| Call `aliexpress.asf.seller.address.get` to verify address records exist  
3| At least one collection address is configured on the AliExpress platform| Call `aliexpress.asf.seller.address.get` and confirm a valid `addressId` is returned  
4| Order exists and is in a shippable state| Call `aliexpress.asf.order.shipping.service.get` with the `tradeOrderId` to confirm logistics info is available  
5| (DBS mode only) Available logistics service routes are confirmed for the destination| Call `aliexpress.asf.package.shipping.service.get` and verify at least one route is returned  
  
## Business Process

### Business Process Overview

### State Machine Description

State| Meaning| Can Transition To| Trigger  
---|---|---|---  
ORDER_RECEIVED| Order placed and awaiting shipment| PACKAGED| Partner calls packaging API  
PACKAGED| Logistics order created; package assigned a packageId| SHIPPED / CANCELLED| Partner calls RTS or Cancel API  
SHIPPED (RTS)| Package declared ready-to-ship; 4PL collection scheduled| IN_TRANSIT| Cainiao 4PL collects the package  
CANCELLED| Packaging order cancelled| PACKAGED (re-pack)| Partner calls cancel/repack API  
DBS_DECLARED| DBS shipment declared with tracking number| IN_TRANSIT| Seller hands over to carrier  
IN_TRANSIT| Package in delivery| DELIVERED| Carrier updates tracking status  
  
## API Call Chain Orchestration

> ⭐ This module is the core orchestration section. It defines the exact API call sequence, data dependencies, and branching logic for both Platform Logistics and DBS shipping modes.

### Main Flow Call Chain (Platform Logistics Mode)

  * **Step 1** : [aliexpress.asf.order.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST) — Query logistics information of the order to determine the delivery mode (Platform Logistics vs. DBS) and available routes. Input: `tradeOrderId`. Output: delivery mode, route level, route details.


  * **Step 2** : [aliexpress.asf.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST) — Retrieve the collection address and return address registered on the platform. Output: `addressId` (used as input for packaging) and `refundAddressId`.


  * **Step 3** : [aliexpress.asf.local2local.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST) — Create a logistics order (packaging). Supports sub-order level quantity selection. Input: `tradeOrderId`, `tradeOrderItemId`, `quantity`, `addressId`, `sendOption`, `solutionCode`. Output: `packageId`.


  * **Step 4** : [aliexpress.asf.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST) — Declare the packaged order as ready-to-ship. After RTS, Cainiao 4PL will collect the package at the specified collection address. Input: `packageId` from Step 3.


  * **Step 5** : [aliexpress.asf.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST) — Query waybill information. The Partner must print the waybill and physically attach it to the package exterior. Input: `packageId`. Output: waybill data for printing.



### Scenario Branches

Scenario| Description| Key Field Differences  
---|---|---  
Platform Logistics (online)| Cainiao 4PL collects the package; full online flow via pack → RTS → waybill query| Uses `addressId`, `solutionCode`, `sendOption`; RTS triggers 4PL collection  
DBS (seller self-shipment)| Seller arranges own carrier; must query available routes first, then declare shipment with `shipmentProviderCode` and `trackingNumber`| Uses `shipmentProviderCode`, `trackingNumber`; no RTS step  
DBS with sub-order split| Same as DBS but supports splitting one sub-order across multiple packages| Uses `aliexpress.asf.local2local.sub.declareship`; supports quantity-level splitting  
Pick-up Order (Saudi Arabia only)| Special packaging flow for pick-up orders in Saudi Arabia| Uses `aliexpress.asf.local2local.self.pickup.declareship`  
  
## Business Rules

### Core Business Rules

Rule Item| Rule Description| Consequence of Violation  
---|---|---  
Delivery mode determination| Always call `aliexpress.asf.order.shipping.service.get` before packaging to identify whether the order uses Platform Logistics or DBS mode| Packaging call may fail or route to wrong fulfillment path  
DBS route query mandatory| When using DBS mode, `aliexpress.asf.package.shipping.service.get` must be called first to obtain a valid `shipmentProviderCode`| DBS declare-ship call will be rejected without a valid provider code  
Address prerequisite| `addressId` for packaging must come from `aliexpress.asf.seller.address.get`; do not hard-code address values| Packaging will fail if address is invalid or not registered  
RTS after packaging only| The RTS interface requires a valid `packageId` returned by the packaging interface; RTS cannot be called without prior packaging| RTS call will return an error  
Waybill attachment| After querying waybill information, the Partner must print and physically attach the waybill to the package exterior before handover| Package may be rejected at collection point  
Cancel before collection| Package cancellation (`aliexpress.asf.platform.logistics.repack`) is only valid before the 4PL collection occurs| Cancellation request will fail if package is already collected  
Package query time range| `aliexpress.asf.fulfillment.package.query` supports a maximum query window of 90 days and returns at most 50 packages per call| Query will fail or return incomplete results if limits are exceeded  
Unreachable preference| When the handling method is set to `UNREACHABLE_RETURN`, the return threshold amount and currency must be provided| Update call will fail without required threshold fields  
  
### Key Enumeration Values

Enum Value| Meaning| Business Processing Difference| Affects Branch  
---|---|---|---  
`DOOR_PICKUP`| sendOption: Cainiao 4PL picks up at seller's door| 4PL schedules collection at the specified address| Yes — triggers 4PL collection flow  
`SELF_SEND`| sendOption: Seller self-delivers to a drop-off point| Seller must bring the package to the designated location| Yes — no 4PL pickup scheduled  
`DESTROY`| Unreachable preference: destroy the package| No return shipment is arranged| Yes — no return logistics  
`UNREACHABLE_RETURN`| Unreachable preference: return the package| Return threshold amount and currency are required| Yes — return logistics arranged  
  
### Key Field Rules

Field| Rule  
---|---  
`addressId`| Must be obtained from `aliexpress.asf.seller.address.get`; represents the collection address  
`refundAddressId`| Optional; if omitted, the platform default return address is used  
`solutionCode`| Line/route code (e.g., `AE_XX`); determines the logistics service line used for the package  
`sendOption`| Accepts `DOOR_PICKUP` or `SELF_SEND`; determines collection method  
`quantity`| Number of items from the sub-order to include in this package; supports partial quantity for split packaging  
`shipmentProviderCode`| (DBS only) Must be obtained from `aliexpress.asf.package.shipping.service.get` response  
`trackingNumber`| (DBS only) The waybill/tracking number assigned by the seller's chosen carrier  
  
## Special Scenarios and Exception Handling

### Cancel and Re-pack a Package

**Scenario Description:** The Partner needs to cancel a previously created packaging order (e.g., wrong item quantity or incorrect address was used).

**Processing Steps:**

  * Call `aliexpress.asf.platform.logistics.repack` with the `packageId` to cancel the packaging order.


  * After successful cancellation, re-invoke the packaging interface with corrected parameters.


  * Cancellation is only possible before the 4PL provider has collected the package.



### Modify DBS Shipping Information

**Scenario Description:** The seller needs to change the tracking number or logistics service provider after DBS shipment has been declared.

**Processing Steps:**

  * Call `aliexpress.asf.dbs.declare.ship.modify` with updated `trackingNumber` and/or `shipmentProviderCode`.


  * Ensure the new `shipmentProviderCode` is a valid code obtained from `aliexpress.asf.package.shipping.service.get`.



### Unreachable Destination Handling

**Scenario Description:** A package cannot be delivered to the destination and the Partner needs to define the handling preference.

**Processing Steps:**

  * Call `aliexpress.asf.local.unreachable.preference.update` to set the preference per country: `DESTROY` or `UNREACHABLE_RETURN`.


  * If `UNREACHABLE_RETURN` is selected, provide the return threshold amount and currency.


  * Call `aliexpress.asf.local.unreachable.preference.query` to verify the current settings; omit the country code to retrieve all configured preferences.



### Pick-up Order Packaging (Saudi Arabia Only)

**Scenario Description:** Orders in Saudi Arabia that use a pick-up fulfillment model require a dedicated packaging interface.

**Processing Steps:**

  * Call `aliexpress.asf.local2local.self.pickup.declareship` to package pick-up orders.


  * This interface is only applicable to Saudi Arabia; do not use for other countries.



## Related API Index

API Name| Request Method| Brief Purpose  
---|---|---  
[aliexpress.asf.package.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)| GET/POST| Query available shipping routes for a package (required for DBS mode)  
[aliexpress.asf.order.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST)| GET/POST| Query logistics info of orders including delivery mode and route level  
[aliexpress.asf.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST)| GET/POST| **Query merchant collection and return addresses**  
[ aliexpress.asf.local2local.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)| GET/POST| **Create packaging order with sub-order quantity selection (Platform Logistics)**  
[ aliexpress.asf.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)| GET/POST| **Declare package as ready-to-ship; triggers 4PL collection**  
[ aliexpress.asf.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)| GET/POST| **Query waybill information for printing**  
[ aliexpress.asf.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)| GET/POST| Cancel an online shipping packaging order  
[aliexpress.asf.dbs.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST)| GET/POST| DBS packaging and shipping declaration  
[aliexpress.asf.local2local.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST)| GET/POST| DBS packaging with sub-order split support  
[aliexpress.asf.dbs.declare.ship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST)| GET/POST| Modify DBS shipping information (tracking number / provider)  
[aliexpress.asf.local2local.self.pickup.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST)| GET/POST| Pick-up order packaging (Saudi Arabia only)  
[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)| GET/POST| Query package list with tracking numbers and carrier info (max 90 days, 50 packages)  
[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)| GET/POST| Set unreachable destination handling preference per country  
[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)| GET/POST| Query current unreachable preference settings  
  
## Testing Process

Step| Test Action| Verification Method  
---|---|---  
1| Call `aliexpress.asf.seller.address.get` to retrieve collection address| Confirm a valid `addressId` is returned  
2| Call `aliexpress.asf.order.shipping.service.get` with a test order ID| Confirm delivery mode and route info are returned  
3| (DBS only) Call `aliexpress.asf.package.shipping.service.get` with order and sub-order IDs| Confirm at least one available route with `shipmentProviderCode` is returned  
4| Call `aliexpress.asf.local2local.split.quantity.rts.pack` with valid parameters| Confirm a `packageId` is returned in the response  
5| Call `aliexpress.asf.platform.logistics.rts` with the `packageId` from Step 4| Confirm RTS declaration succeeds  
6| Call `aliexpress.asf.platform.logistics.document.query` with the `packageId`| Confirm waybill data is returned and printable  
7| Call `aliexpress.asf.platform.logistics.repack` to cancel the package| Confirm cancellation succeeds (before collection)  
8| (DBS) Call `aliexpress.asf.dbs.declareship` or `aliexpress.asf.local2local.sub.declareship`| Confirm DBS shipment is declared with tracking number  
9| Call `aliexpress.asf.fulfillment.package.query` with a time range| Confirm package list is returned within 90-day / 50-package limits  
  
> **Note:** All testing should be performed in the pre-production (sandbox) environment first. Ensure test orders are in a shippable state. The RTS step in sandbox will not trigger actual 4PL collection. Verify all API responses for error codes before proceeding to production integration.

## FAQ

**Q: Is it mandatory to call**` aliexpress.asf.package.shipping.service.get`**before packaging?**

A: For Platform Logistics mode, this interface is optional. For DBS mode, it is required — you must obtain a valid `shipmentProviderCode` from this interface before calling the DBS declare-ship API.

**Q: What is the difference between**` aliexpress.asf.dbs.declareship`**and**` aliexpress.asf.local2local.sub.declareship`**?**

A: Both are used for DBS (seller self-shipment) mode. The key difference is that `aliexpress.asf.local2local.sub.declareship` supports splitting a single sub-order into multiple packages with quantity-level control, while `aliexpress.asf.dbs.declareship` handles standard DBS declaration without sub-order splitting.

**Q: Can I cancel a package after the 4PL provider has collected it?**

A: No. The cancel/repack interface (`aliexpress.asf.platform.logistics.repack`) is only effective before the Cainiao 4PL provider collects the package. Once collected, cancellation is no longer possible.

**Q: What are the limits for querying package lists?**

A: The `aliexpress.asf.fulfillment.package.query` interface supports a maximum query window of 90 days. Both start time and end time must be provided if a time filter is used. A maximum of 50 packages can be returned per call.

**Q: How do I handle packages that cannot be delivered to the destination?**

A: Use `aliexpress.asf.local.unreachable.preference.update` to configure the handling method per country: `DESTROY` (package is destroyed) or `UNREACHABLE_RETURN` (package is returned). If you choose return, you must also provide the return threshold amount and currency.

**Q: Which interface should I use for pick-up orders in Saudi Arabia?**

A: Use `aliexpress.asf.local2local.self.pickup.declareship`. This interface is exclusively available for pick-up orders in Saudi Arabia and should not be used for other countries or order types.

## Appendix: Complete Request/Response Examples

### Platform Logistics Packaging Request

**Scenario Description:** Partner creates a packaging order for a Platform Logistics order with self-delivery (SELF_SEND) option.

Request Example

Response Example

### DBS Packaging and Shipping Request

**Scenario Description:** Seller declares a DBS shipment using a logistics service provider code obtained from the available routes query.

**Key Differences:** Uses `shipmentProviderCode` and `trackingNumber` instead of `addressId` and `solutionCode`; no RTS step is needed.

Request Example

Response Example

---

## 中文原文

## 概述

本方案面向 AliExpress 海外托管（AE Local）业务场景，指导 Partner 通过开放平台物流类 API 完成从订单发货到物流跟踪的端到端集成。方案覆盖两种发货模式：**平台物流模式** （在线打包、发货、揽收、面单打印）和 **DBS 商家自发货模式** （商家自行选择物流服务商并发货）。上游对接交易订单，下游对接物流服务商揽收与末端配送，是履约链路中的核心环节。

> **涉及的核心API：** `aliexpress.asf.local2local.split.quantity.rts.pack`、`aliexpress.asf.platform.logistics.rts`、`aliexpress.asf.platform.logistics.document.query`、`aliexpress.asf.dbs.declareship`、`aliexpress.asf.local2local.sub.declareship`

## 适用范围

维度| 适用范围  
---|---  
账号类型| 已开通海外托管业务的商家/Partner  
国家/地区| 支持海外托管业务的国家/地区；其中上门揽收打包接口（`aliexpress.asf.local2local.self.pickup.declareship`）仅支持沙特阿拉伯  
业务模式| 平台物流模式（在线打包发货）、DBS 商家自发货模式  
商品类型| 适用于常规实物商品订单的物流履约  
不适用| 跨境（CB）业务场景不适用本方案  
  
## 前置条件

序号| 前置条件| 验证方式  
---|---|---  
1| 商家已在 AliExpress 平台维护揽收地址和退货地址| 调用 `aliexpress.asf.seller.address.get` 验证，确认返回有效的 `addressId`  
2| 已获取待发货订单的主订单号和子订单号| 通过订单相关接口获取 `tradeOrderId` 和 `tradeOrderItemId`  
3| （DBS 模式）已确认可用物流服务| 调用 `aliexpress.asf.package.shipping.service.get` 验证，确认返回可用物流线路及 `shipmentProviderCode`  
4| 应用已获得物流类 API 的调用权限| 在开放平台控制台确认已订阅物流相关 API 权限  
  
## 业务流程

### 业务流程总览图

### 状态机说明

状态码| 含义| 可流转至| 触发方式  
---|---|---|---  
已打包| 平台物流模式下打包接口调用成功，物流订单已创建| 已发货 / 已取消| 调用 `aliexpress.asf.local2local.split.quantity.rts.pack`  
已发货| 发货接口调用成功，等待物流服务商揽收| 揽收中| 调用 `aliexpress.asf.platform.logistics.rts`  
已取消| 打包订单已取消| 已打包（重新打包）| 调用 `aliexpress.asf.platform.logistics.repack`  
DBS已发货| DBS 模式下打包发货完成| DBS已修改| 调用 `aliexpress.asf.dbs.declareship` 或 `aliexpress.asf.local2local.sub.declareship`  
DBS已修改| DBS 发货信息已修改（运单号或物流服务商）| —| 调用 `aliexpress.asf.dbs.declare.ship.modify`  
  
## API调用链编排

> ⭐ 此模块为核心编排，描述平台物流模式和 DBS 商家自发货模式下的 API 调用顺序与数据流转。

### 主流程调用链

  * **步骤1** ：[aliexpress.asf.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST) — 查询商家在平台维护的揽收地址和退货地址，返回的 `addressId` 作为打包接口的入参。此接口为必接接口。


  * **步骤2** ：[aliexpress.asf.local2local.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST) — 平台物流模式在线打包，支持子单数量选择，返回包裹ID。此接口为必接接口，仅支持平台物流线路打包。


  * **步骤3** ：[aliexpress.asf.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST) — 使用打包接口返回的包裹ID调用发货接口，触发后菜鸟4PL服务商将到指定揽收地址揽收包裹。此接口为必接接口。


  * **步骤4** ：[aliexpress.asf.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST) — 查询包裹面单信息，需打印面单并贴附于包裹外部。此接口为必接接口。


  * **步骤5（DBS模式）** ：[aliexpress.asf.package.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST) — 查询包裹可用物流线路，使用平台物流服务时可选，使用 DBS 模式时必接。


  * **步骤6（DBS模式）** ：[aliexpress.asf.dbs.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST) — DBS 打包发货，需将步骤5返回的 `shipmentProviderCode` 作为入参。DBS 模式必接。


  * **步骤7（DBS模式，支持拆单）** ：[aliexpress.asf.local2local.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST) — 支持将子单拆分为多个包裹进行商家自发货，同样需先调用步骤5获取 `shipmentProviderCode`。DBS 模式必接。


  * **步骤8（DBS模式，可选）** ：[aliexpress.asf.dbs.declare.ship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST) — 修改 DBS 发货信息，可更换运单号（`trackingNumber`）或物流服务商（`shipmentProviderCode`）。DBS 模式必接。


  * **辅助查询** ：[aliexpress.asf.order.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST) — 查询订单物流信息，包括子订单包裹使用的线路、线路等级及发货模式（DBS 或平台物流）。可选接口。


  * **辅助查询** ：[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST) — 查询包裹列表，获取跟踪号、发货人、承运商和配送代理信息。


  * **辅助设置** ：[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST) / [aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST) — 设置/查询不同国家不可达目的地的处理方式。



### 场景分支

场景| 说明| 特征字段差异  
---|---|---  
平台物流模式| 使用平台物流线路在线打包发货，由菜鸟4PL服务商上门揽收| 需传入 `addressId`（揽收地址）、`sendOption`（DOOR_PICKUP/SELF_SEND）、`solutionCode`（线路编码）  
DBS 商家自发货模式| 商家自行选择物流服务商发货| 需传入 `shipmentProviderCode`（来自可用物流服务查询接口）  
DBS 子单拆包发货| 将子单拆分为多个包裹分别发货| 使用 `aliexpress.asf.local2local.sub.declareship`，支持子单维度拆分  
上门揽收订单打包| 仅支持沙特阿拉伯| 使用 `aliexpress.asf.local2local.self.pickup.declareship`  
  
## 业务规则

### 核心业务规则

规则项| 规则说明| 违反后果  
---|---|---  
打包接口仅支持平台物流线路| `aliexpress.asf.local2local.split.quantity.rts.pack` 仅支持平台物流线路打包| 非平台物流线路调用将失败  
发货接口仅支持平台物流线路| `aliexpress.asf.platform.logistics.rts` 仅支持平台物流线路的包裹发货| 非平台物流包裹无法通过此接口发货  
DBS 发货前必须查询可用物流服务| 调用 DBS 打包发货接口前，须先调用 `aliexpress.asf.package.shipping.service.get` 获取 `shipmentProviderCode`| 缺少有效物流服务商编码将导致发货失败  
发货接口依赖打包返回的包裹ID| RTS 发货接口须使用打包接口返回的包裹ID作为入参| 传入无效包裹ID将导致发货失败  
包裹查询时间范围限制| `aliexpress.asf.fulfillment.package.query` 最多支持查询90天数据，单次最多查询50个包裹；若传入时间则开始时间和结束时间必须同时填写| 超出限制将查询失败或返回不完整数据  
不可达偏好退回须设阈值| 不可达处理方式选择退回（UNREACHABLE_RETURN）时，必须传入退回阈值金额和币种| 缺少阈值信息将设置失败  
上门揽收打包仅限沙特| `aliexpress.asf.local2local.self.pickup.declareship` 仅支持沙特阿拉伯| 其他国家调用将不支持  
  
### 关键枚举值业务规则表

枚举值| 含义| 业务处理差异| 是否影响分支  
---|---|---|---  
DOOR_PICKUP| 上门揽收| 物流服务商到商家指定地址上门揽收包裹| 是，影响 API调用链编排 中打包接口的 `sendOption` 传值  
SELF_SEND| 商家自送| 商家自行将包裹送至指定揽收点| 是，影响 API调用链编排 中打包接口的 `sendOption` 传值  
DESTROY| 不可达销毁| 包裹到达不可达目的地时执行销毁处理| 是，影响不可达偏好设置接口的处理方式选择  
UNREACHABLE_RETURN| 不可达退回| 包裹到达不可达目的地时执行退回，须同时设置退回阈值金额和币种| 是，影响不可达偏好设置接口的必传参数  
  
### 关键字段规则

字段| 所属接口| 填写规则  
---|---|---  
`addressId`| 打包接口| 必传，来源于 `aliexpress.asf.seller.address.get` 返回的揽收地址ID  
`refundAddressId`| 打包接口| 选填，退货地址ID，同样来源于商家地址查询接口  
`solutionCode`| 打包接口| 选填，平台物流线路编码（如 `AE_XX`）  
`tradeOrderItemSupportItemDTOS`| 打包接口| 必传，子订单信息数组，包含 `tradeOrderItemId`（子订单号）和 `quantity`（数量），支持按子单选择数量打包  
`shipmentProviderCode`| DBS 打包发货接口| 必传，来源于 `aliexpress.asf.package.shipping.service.get` 返回的可用物流服务编码  
`trackingNumber`| DBS 修改发货信息接口| 用于更换运单号  
  
## 特殊场景与异常处理

### 取消已打包的包裹

**场景描述：** 平台物流模式下，打包后需要取消物流订单重新打包。

**处理要点：**

  * 调用 [aliexpress.asf.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST) 取消在线打包订单


  * 取消成功后可重新调用打包接口创建新的物流订单


  * 此接口为必接接口



### DBS 发货信息修改

**场景描述：** DBS 模式下发货后需要更换运单号或物流服务商。

**处理要点：**

  * 调用 [aliexpress.asf.dbs.declare.ship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST) 修改发货信息


  * 通过修改 `trackingNumber` 更换运单号


  * 通过修改 `shipmentProviderCode` 更换物流服务商



### 子单拆包发货

**场景描述：** 一个订单中的子单需要拆分为多个包裹分别发货。

**处理要点：**

  * 使用 [aliexpress.asf.local2local.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST) 进行子单维度拆包发货


  * 调用前须先调用 `aliexpress.asf.package.shipping.service.get` 查询可用物流服务


  * 将查询到的 `shipmentProviderCode` 作为本接口入参



### 沙特阿拉伯上门揽收订单打包

**场景描述：** 沙特阿拉伯地区的上门揽收订单需要单独打包。

**处理要点：**

  * 使用 [aliexpress.asf.local2local.self.pickup.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST) 进行上门揽收订单打包


  * 此接口仅支持沙特阿拉伯，其他国家不可使用



### 不可达目的地偏好设置

**场景描述：** 商家需要预设包裹到达不可达目的地时的处理方式。

**处理要点：**

  * 调用 [aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST) 按国家设置处理方式


  * 处理方式包括：销毁（DESTROY）和退回（UNREACHABLE_RETURN）


  * 选择退回时，必须传入退回阈值金额和币种


  * 可调用 [aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST) 查询当前设置；不传国家编码时返回全部已设置的处理方式



## 相关API索引

接口名称| 请求方法| 简要用途  
---|---|---  
[aliexpress.asf.package.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.package.shipping.service.get&methodType=GET/POST)| GET/POST| **查询包裹可用物流线路；DBS模式必接，平台物流模式可选**  
[ aliexpress.asf.order.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.order.shipping.service.get&methodType=GET/POST)| GET/POST| 查询订单物流信息（线路、等级、发货模式），可选  
[aliexpress.asf.seller.address.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.seller.address.get&methodType=GET/POST)| GET/POST| **查询商家揽收地址和退货地址，必接**  
[ aliexpress.asf.local2local.split.quantity.rts.pack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.split.quantity.rts.pack&methodType=GET/POST)| GET/POST| **平台物流在线打包，支持子单数量选择，必接**  
[ aliexpress.asf.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.rts&methodType=GET/POST)| GET/POST| **平台物流发货，触发4PL服务商揽收，必接**  
[ aliexpress.asf.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.document.query&methodType=GET/POST)| GET/POST| **查询面单信息用于打印，必接**  
[ aliexpress.asf.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.platform.logistics.repack&methodType=GET/POST)| GET/POST| **取消在线打包订单，必接**  
[ aliexpress.asf.dbs.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declareship&methodType=GET/POST)| GET/POST| **DBS打包发货，DBS模式必接**  
[ aliexpress.asf.local2local.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.sub.declareship&methodType=GET/POST)| GET/POST| **DBS打包发货（支持子单拆包），DBS模式必接**  
[ aliexpress.asf.dbs.declare.ship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.dbs.declare.ship.modify&methodType=GET/POST)| GET/POST| **修改DBS发货信息（运单号/物流服务商），DBS模式必接**  
[ aliexpress.asf.local2local.self.pickup.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local2local.self.pickup.declareship&methodType=GET/POST)| GET/POST| 上门揽收订单打包，仅限沙特阿拉伯  
[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)| GET/POST| 查询包裹列表（跟踪号、承运商等），最多90天、单次50个  
[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)| GET/POST| 设置不可达目的地处理偏好（销毁/退回）  
[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)| GET/POST| 查询不可达处理偏好设置  
  
## 测试流程

步骤| 测试动作| 验证方式  
---|---|---  
1| 调用商家地址查询接口获取揽收地址| 确认返回有效的 `addressId` 和退货地址  
2| 调用可用物流服务查询接口（输入主订单号和子订单号）| 确认返回至少一条可用物流线路及 `shipmentProviderCode`  
3| （平台物流模式）调用打包接口，传入订单号、子订单信息、揽收地址等| 确认返回包裹ID  
4| （平台物流模式）调用发货接口，传入打包返回的包裹ID| 确认发货成功，触发揽收流程  
5| （平台物流模式）调用面单查询接口| 确认返回完整面单信息，可正常打印  
6| （平台物流模式）调用取消包裹接口后重新打包| 确认取消成功且可重新打包  
7| （DBS模式）调用DBS打包发货接口，传入 `shipmentProviderCode`| 确认发货成功  
8| （DBS模式）调用子单拆包发货接口| 确认子单可拆分为多个包裹发货  
9| （DBS模式）调用修改发货信息接口更换运单号| 确认修改成功  
10| 调用包裹列表查询接口（设置时间范围）| 确认返回包裹跟踪号、承运商等信息，验证90天和50个包裹限制  
11| 设置不可达偏好为退回模式（含阈值金额和币种）| 确认设置成功，再通过查询接口验证  
  
> **注意：** 测试时请确认使用测试环境或沙箱账号，避免对真实订单产生影响。打包接口和发货接口仅支持平台物流线路，测试 DBS 模式时请使用对应的 DBS 接口。包裹查询接口如传入时间参数，开始时间和结束时间必须同时填写。

## FAQ

**Q：平台物流模式和 DBS 模式的核心区别是什么？**

A：平台物流模式使用平台提供的物流线路，通过打包接口创建物流订单后由菜鸟4PL服务商上门揽收，需依次调用打包、发货、面单查询接口；DBS 模式为商家自发货，商家需先查询可用物流服务获取 `shipmentProviderCode`，再调用 DBS 打包发货接口自行完成发货。

**Q：打包接口的**` sendOption`**字段有哪些取值？**

A：`sendOption` 支持两个值：`DOOR_PICKUP`（上门揽收，物流服务商到揽收地址取件）和 `SELF_SEND`（商家自送，商家自行将包裹送至揽收点）。该字段为选填。

**Q：DBS 模式下为什么必须先调用可用物流服务查询接口？**

A：DBS 打包发货接口需要传入 `shipmentProviderCode`（物流服务商编码），该编码只能通过 `aliexpress.asf.package.shipping.service.get` 接口查询获得。使用平台物流服务时该查询接口为可选，但使用 DBS 模式时为必接。

**Q：包裹查询接口有哪些限制？**

A：`aliexpress.asf.fulfillment.package.query` 最多支持查询90天的数据，单次最多查询50个包裹。如果传入时间条件，开始时间和结束时间必须同时填写。

**Q：不可达偏好设置为退回时需要注意什么？**

A：选择退回（UNREACHABLE_RETURN）处理方式时，必须同时传入退回阈值金额和币种，否则设置将失败。选择销毁（DESTROY）则无需额外参数。

**Q：上门揽收订单打包接口适用于哪些国家？**

A：`aliexpress.asf.local2local.self.pickup.declareship` 仅支持沙特阿拉伯，其他国家/地区不适用。

## 附录：完整请求/响应示例

### 平台物流模式打包

**场景描述：** 使用平台物流线路对订单进行在线打包，支持子单数量选择。

请求示例

响应示例

（响应示例为结构示意，实际字段请以 API 文档为准）

**打包接口请求参数说明：**

参数名称| 参数类型| 必须| 描述  
---|---|---|---  
sellerId| String| 是| 商家ID  
tradeOrderId| Number| 是| 主订单号  
tradeOrderItemSupportItemDTOS| Object[]| 是| 子订单信息  
\- tradeOrderItemId| Number| 是| 子订单号  
\- quantity| Number| 是| 打包数量  
addressId| Number| 是| 揽收地址ID  
refundAddressId| String| 否| 退货地址ID  
sendOption| String| 否| 上门揽收：DOOR_PICKUP；自送：SELF_SEND  
solutionCode| String| 否| 线路编码（如 AE_XX）  
  
### DBS 商家自发货模式

**场景描述：** 商家使用 DBS 模式自行选择物流服务商完成打包发货。

**关键差异点：**

  * 需先调用可用物流服务查询接口获取 `shipmentProviderCode`


  * 无需调用平台物流的打包和面单查询接口


  * 如需子单拆包，使用 `aliexpress.asf.local2local.sub.declareship`



请求示例（结构示意）

（请求示例为结构示意，实际参数请以 API 文档为准）

响应示例（结构示意）

（响应示例为结构示意，实际字段请以 API 文档为准）
