# Direct Logistic Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9518
- **Section**: Open Platform / Overseas Developers / Solution
- **docId**: 9518
- **Author**: 万历
- **Last modified**: 2026-09-11 14:33:16
- **Views**: 14888

---

## Overview

This solution describes how an ISV Partner integrates the AliExpress Local (overseas hosting) logistics API set to complete the end-to-end shipment declaration process for overseas-hosting merchants. It sits downstream of trade order creation and upstream of carrier pickup/delivery: after a trade order is placed, the Partner queries the available shipping routes for the order, then declares shipment either **offline** (merchant arranges own carrier and declares the waybill number) or **online** (platform logistics route with RTS packing, waybill printing and shipment declaration), and finally tracks the resulting packages.

> **Core APIs involved:** `aliexpress.asf.local.supply.shipping.service.get`, `aliexpress.asf.local.supply.batch.declareship`, `aliexpress.asf.local.supply.declareship.modify`, `aliexpress.asf.local.supply.sub.declareship`, `aliexpress.asf.local.supply.split.quantity.rts.pack`, `aliexpress.asf.local.supply.platform.logistics.rts`, `aliexpress.asf.local.supply.platform.logistics.document.query`, `aliexpress.asf.local.supply.platform.logistics.repack`, `aliexpress.asf.local.supply.seller.address.get`, `aliexpress.asf.fulfillment.package.query`, `aliexpress.asf.local.unreachable.preference.update`, `aliexpress.asf.local.unreachable.preference.query`

## Applicable Scope

Dimension| Scope  
---|---  
Account type| AliExpress overseas hosting (local supply) sellers and their authorized ISV Partners  
Country/Region| Online shipping mode currently supports the United States, Mexico, Poland, and cross-border overseas custody scenarios; offline shipping applies to routes returned with `deliveryMode = DBS`  
Business mode| Overseas hosting (AE Local) order fulfillment and shipment declaration  
Product type| General trade orders under overseas hosting that have available shipping routes returned by the route query API  
Not applicable| Routes not returned by `aliexpress.asf.local.supply.shipping.service.get`; online packing only supports platform logistics routes  
  
## Prerequisites

No.| Prerequisite| Verification method  
---|---|---  
1| The merchant has an active overseas hosting trade order (main order + sub-orders)| Pass `tradeOrderId` and `tradeOrderItemIdList` into `aliexpress.asf.local.supply.shipping.service.get` and confirm a non-empty route list is returned  
2| The merchant has maintained pickup and refund addresses on the platform (required for online shipping)| Call `aliexpress.asf.local.supply.seller.address.get` with `addressType = pickup` / `refund` and confirm address lists with `addressId` are returned  
3| At least one available shipping route exists for the order, with a known `deliveryMode` (DBS or ONLINE)| Check `deliveryMode` in the response of `aliexpress.asf.local.supply.shipping.service.get`  
4| For online shipping, a platform logistics route (`solutionCode`) is selected| Confirm the route is a platform logistics route before calling `aliexpress.asf.local.supply.split.quantity.rts.pack`  
  
## Business Flow

### Business Flow Overview

The end-to-end flow:

  1. **Query shipping routes** — call `aliexpress.asf.local.supply.shipping.service.get` with the main trade order, sub-order list and seller ID. This is a mandatory access interface.


  2. **Branch by**` deliveryMode` — `DBS` routes only support offline shipment declaration; `ONLINE` routes only support the online shipping mode.


  3. **Offline path** — declare shipment via `aliexpress.asf.local.supply.batch.declareship` (whole order) or `aliexpress.asf.local.supply.sub.declareship` (supports splitting sub-orders); corrections are made via `aliexpress.asf.local.supply.declareship.modify`.


  4. **Online path** — query seller addresses, perform RTS packing via `aliexpress.asf.local.supply.split.quantity.rts.pack`, print the waybill via `aliexpress.asf.local.supply.platform.logistics.document.query`, then declare shipment via `aliexpress.asf.local.supply.platform.logistics.rts`. Packages may be cancelled via `aliexpress.asf.local.supply.platform.logistics.repack` before a waybill number is assigned.


  5. **Tracking** — query package status, tracking numbers and service providers via `aliexpress.asf.fulfillment.package.query`.



## API Call Chain Orchestration

> ⭐ This module is the core orchestration of the overseas hosting shipment declaration process. The route query API determines which branch (offline DBS or online platform logistics) the Partner must follow.

### Main Flow Call Chain

  * **Step 1** : [aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST) — Input: `tradeOrderId`, `tradeOrderItemIdList`, `sellerId`. Output: `shipmentProviderDTOList` containing `shipmentProviderName`, `shipmentProviderCode`, `deliveryMode` and `carrierInfoDTOList`. The `shipmentProviderCode` returned here is used as the line code input for the offline declaration APIs, and `deliveryMode` decides the branch.


  * **Step 2a (offline, deliveryMode = DBS)** : [aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST) — Input: `tradeOrderId`, `tradeOrderItemIdList`, `trackingNumber`, `shippingServiceCode` (from Step 1), optional `carrierCode` (required for Seller Shipping routes). Output: `successPackageInfoList` / `failPackageInfoList` with `errorCode` and `errorMsg`.


  * **Step 2a-opt (offline split)** : [aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST) — Input: `tradeOrderId`, `subTradeOrderList` (each with `tradeOrderLineId`, `sendType` = all/part, and `shipmentList` containing `serviceName` = line code from Step 1, `logisticsNo`, optional `carrierCode` for virtual lines). Output: per-sub-order shipment results.


  * **Step 2a-opt (offline correction)** : [aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST) — Input: `tradeOrderId`, `tradeOrderItemIdList`, original `trackingNumber`, `modifyTrackingNumber`, `modifyShippingServiceCode`, optional `carrierCode`. Output: modified `trackingNumber` and `solutionCode`.


  * **Step 2b-1 (online, deliveryMode = ONLINE)** : `aliexpress.asf.local.supply.seller.address.get` — Input: `addressType` (pickup/refund), `locale`. Output: `pickupSellerAddressList` / `refundSellerAddressList` with `addressId` used in the packing call.


  * **Step 2b-2 (online)** : `aliexpress.asf.local.supply.split.quantity.rts.pack` — Input: `sellerId`, `tradeOrderId`, `tradeOrderItemSupportItemDTOS` (sub-order ID + quantity), `addressId`, optional `refundAddressId`, `sendOption` (DOOR_PICKUP / SELF_SEND), `solutionCode`. Output: `trackingNumber` and `fulfillmentPackageId`.


  * **Step 2b-3 (online)** : [aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST) — Input: `documentType = WAY_BILL`, `queryDocumentRequestList` (`packageId` / `tradeOrderId` / `trackingNumber`), `locale`. Output: waybill `bytes` for printing and affixing to the parcel.


  * **Step 2b-4 (online)** : [aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST) — Input: `tradeOrderId`, `locale`, and either `packageId` or `trackingNumber`. Output: shipment declaration result with `tradeOrderId` and `trackingNumber`.


  * **Step 2b-opt (online cancel)** : [aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST) — Input: `tradeOrderId`, `locale`, optional `packageId` / `trackingNumber`. Cancels a packed package (only before a waybill number is assigned).


  * **Step 3** : [aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST) — Input: `tradeOrderId` / `packageId` or a creation time range (max 90 days), pagination (`pageSize` max 50). Output: package list with `trackingNumber`, `status`, `shippingProviderCode`, `deliveryServiceProvider`, `pickupServiceProvider`, `waybillAssignFailedReason`.


  * **Supporting** : [aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST) and [aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST) — set and query per-country handling preferences (destroy / return) for unreachable destinations.



### Scenario Branches

Scenario| Description| Key field differences  
---|---|---  
Offline shipment (DBS)| Merchant uses own carrier; Partner declares the waybill number offline| `deliveryMode = DBS`; requires `shippingServiceCode` \+ `trackingNumber`; `carrierCode` required for Seller Shipping routes  
Offline split shipment| Sub-orders of one main order are shipped in separate packages| Uses `subTradeOrderList` with `sendType` = `all` or `part`, and per-package `serviceName` \+ `logisticsNo`  
Online shipment (ONLINE)| Platform logistics route with RTS packing and platform-assigned waybill| `deliveryMode = ONLINE`; requires `addressId`, `solutionCode`; waybill comes from packing response, not from the merchant  
Unreachable preference management| Merchant configures how unreachable-destination parcels are handled| `dealType` = `DESTROY` or `UNREACHABLE_RETURN`; return requires `returnAmount` \+ `returnAmountCurrency`  
  
## Business Rules

### Core Business Rules

Rule| Description| Consequence of violation  
---|---|---  
Route query is mandatory| Before declaring shipment, always call `aliexpress.asf.local.supply.shipping.service.get` to obtain available routes| Shipment declaration may fail or use an unsupported route  
Line code must come from route query| For offline declaration, the `shippingServiceCode` / `serviceName` input must be the `shipmentProviderCode` returned by the route query API| Declaration failure returned in `failPackageInfoList` with `errorCode` / `errorMsg`  
deliveryMode determines shipping mode| `DBS` routes only support offline shipment; `ONLINE` routes only support the online shipping mode| Using the wrong declaration API for the route type will not succeed  
Offline modification limit| A declared offline shipment can be modified at most **2 times within 10 natural days**|  Further modification attempts beyond the limit are rejected  
Online packing supports platform logistics routes only| `aliexpress.asf.local.supply.split.quantity.rts.pack` only supports platform logistics route packing| Non-platform routes cannot be packed online  
Waybill printing scope| Waybill document query only supports parcels that have already been assigned waybill numbers; use the `fulfillmentPackageId` returned by the RTS packing interface| Printing requests for unassigned packages fail  
Package cancellation restriction| An online packed package can be cancelled via the repack API, but once the waybill number is assigned it cannot be cancelled| Cancellation request is rejected after waybill assignment  
Package query limits| `aliexpress.asf.fulfillment.package.query` supports up to 90 days of data and a maximum of 50 packages per query; if a time range is used, both start and end time must be provided| Query failure or incomplete results  
Carrier code requirement| `carrierCode` is required when using the Seller Shipping route (offline), and required for virtual lines (split declaration)| Declaration failure  
Unreachable return threshold| When `dealType = UNREACHABLE_RETURN`, both `returnAmount` and `returnAmountCurrency` must be provided| Preference update fails  
  
### Key Enumeration Values

Enum value| Meaning| Business handling difference| Affects branch (see API Call Chain Orchestration)  
---|---|---|---  
`deliveryMode = DBS`| Offline shipping route| Declare shipment with merchant's own waybill number via offline declaration APIs| Yes — offline branch  
`deliveryMode = ONLINE`| Online shipping route| Use RTS packing + platform waybill + RTS declaration| Yes — online branch  
`sendType = all`| Ship the full quantity of the sub-order| Whole sub-order shipped in the given package| No  
`sendType = part`| Ship partial quantity of the sub-order| Sub-order split across packages| Yes — split scenario  
`sendOption = DOOR_PICKUP`| Door-to-door collection| Carrier picks up at the provided pickup address| No  
`sendOption = SELF_SEND`| Self-delivered to carrier| Merchant delivers the parcel themselves| No  
`addressType = pickup`| Pickup/collection address| Returns `pickupSellerAddressList` used as `addressId` in RTS packing| Yes — online branch  
`addressType = refund`| Return address| Returns `refundSellerAddressList` used as `refundAddressId` in RTS packing| No  
`documentType = WAY_BILL`| Waybill document| Currently the only supported printable document type| No  
`dealType = DESTROY`| Destroy unreachable parcel| No return threshold needed| No  
`dealType = UNREACHABLE_RETURN`| Return unreachable parcel| `returnAmount` and `returnAmountCurrency` are mandatory| No  
  
## Special Scenarios and Exception Handling

### Split Sub-orders and Declare Shipment Separately

  * **Scenario description:** One main trade order contains multiple sub-orders that need to be shipped in separate packages or at different times.


  * **Handling:**


  * Use `aliexpress.asf.local.supply.sub.declareship` with `subTradeOrderList`; for each sub-order set `sendType = all` (full quantity) or `sendType = part` (partial quantity).


  * Each package in `shipmentList` carries its own `serviceName` (line code from the route query) and `logisticsNo` (waybill number); `carrierCode` is required for virtual lines.



### Modify an Offline Declared Shipment

  * **Scenario description:** The merchant entered a wrong waybill number or needs to change the logistics service after offline declaration.


  * **Handling:**


  * Call `aliexpress.asf.local.supply.declareship.modify` with the original `trackingNumber`, the new `modifyTrackingNumber` and `modifyShippingServiceCode`.


  * Respect the limit: at most 2 modifications within 10 natural days.


  * Check `success`, `errorCode` and `errorMsg` in the response data to confirm the modification result.



### Cancel an Online Packed Package

  * **Scenario description:** A package created by RTS packing must be discarded before handover.


  * **Handling:**


  * Call `aliexpress.asf.local.supply.platform.logistics.repack` with `tradeOrderId` and the `packageId` or `trackingNumber`.


  * Cancellation is only possible **before** the waybill number is assigned; afterwards the package cannot be cancelled.



### Waybill Assignment Failure

  * **Scenario description:** An online package has no tracking number because waybill assignment failed.


  * **Handling:**


  * Query `aliexpress.asf.fulfillment.package.query` and read `waybillAssignFailedReason` and `status` for the affected package.


  * Follow the failure reason to correct data (e.g., address or route issues) and repack as needed.



### Unreachable Destination Preference

  * **Scenario description:** The merchant wants to define how parcels to unreachable destinations in a given country are handled.


  * **Handling:**


  * Call `aliexpress.asf.local.unreachable.preference.update` with `countryCode` and `dealType` (`DESTROY` or `UNREACHABLE_RETURN`).


  * For `UNREACHABLE_RETURN`, provide `returnAmount` and `returnAmountCurrency`.


  * Use `aliexpress.asf.local.unreachable.preference.query` to review current settings; omitting `countryCode` returns all configured countries.



## Related API Index

API| Method| Purpose  
---|---|---  
[aliexpress.asf.local.supply.shipping.service.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.shipping.service.get&methodType=GET/POST)| GET/POST| **Query available shipping routes for an order (mandatory access interface)**  
[ aliexpress.asf.local.supply.batch.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.batch.declareship&methodType=GET/POST)| GET/POST| **Offline bulk declaration of shipment (mandatory for offline mode)**  
[ aliexpress.asf.local.supply.declareship.modify](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.declareship.modify&methodType=GET/POST)| GET/POST| **Modify an offline declared shipment (mandatory for offline mode)**  
[ aliexpress.asf.local.supply.sub.declareship](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.sub.declareship&methodType=GET/POST)| GET/POST| Declare shipment with sub-order splitting support  
aliexpress.asf.local.supply.split.quantity.rts.pack| (Please refer to the actual API documentation)| **RTS packing for online platform logistics routes with sub-order quantity selection**  
[ aliexpress.asf.local.supply.platform.logistics.rts](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.rts&methodType=GET/POST)| GET/POST| **RTS declare shipment for online packed packages (mandatory for online mode)**  
[ aliexpress.asf.local.supply.platform.logistics.document.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.document.query&methodType=GET/POST)| GET/POST| **Query and print waybill documents (mandatory for online mode)**  
[ aliexpress.asf.local.supply.platform.logistics.repack](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21458&path=aliexpress.asf.local.supply.platform.logistics.repack&methodType=GET/POST)| GET/POST| Cancel an online packed package (before waybill assignment)  
aliexpress.asf.local.supply.seller.address.get| (Please refer to the actual API documentation)| Query seller pickup and refund addresses maintained on the platform  
[aliexpress.asf.fulfillment.package.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.fulfillment.package.query&methodType=GET/POST)| GET/POST| Query package info: tracking number, providers, status (max 90 days, 50 packages per query)  
[aliexpress.asf.local.unreachable.preference.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.update&methodType=GET/POST)| GET/POST| Set unreachable-destination handling preference per country  
[aliexpress.asf.local.unreachable.preference.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21415&path=aliexpress.asf.local.unreachable.preference.query&methodType=GET/POST)| GET/POST| Query unreachable-destination handling preferences  
  
## Testing Flow

Step| Test action| Verification  
---|---|---  
1| Call the route query API with a real overseas hosting trade order| `success = true` and `shipmentProviderDTOList` is non-empty; note `deliveryMode` of each route  
2 (offline)| Declare shipment with a DBS route using `shipmentProviderCode` as `shippingServiceCode` and a test waybill number| Order appears in `successPackageInfoList`; no entry in `failPackageInfoList`  
3 (offline)| Modify the declared shipment (waybill number / line code)| Response `data.success = true` with updated `trackingNumber` and `solutionCode`  
4 (offline)| Declare a split shipment with `sendType = part` for a sub-order| Per-sub-order results returned with correct `serviceName` and `logisticsNo`  
5 (online)| Query pickup and refund addresses| `pickupSellerAddressList` / `refundSellerAddressList` returned with valid `addressId`  
6 (online)| Perform RTS packing with a platform logistics route| `trackingNumber` and `fulfillmentPackageId` returned  
7 (online)| Query the waybill document with `documentType = WAY_BILL`| `bytes` content returned and renderable for printing  
8 (online)| Declare shipment via the RTS interface using `packageId` or `trackingNumber`| Response `success = true` with `tradeOrderId` and `trackingNumber`  
9 (online)| Cancel a freshly packed package before waybill assignment| Cancel result returned successfully  
10| Query package info by order or time range| Package list returned with `status`, `trackingNumber` and provider fields  
11| Set and query an unreachable preference (both DESTROY and UNREACHABLE_RETURN)| Update succeeds; query returns the configured `dealType` and, for return, threshold amount and currency  
  
> **Note:** Online shipping mode is currently supported for the United States, Mexico, Poland and cross-border overseas custody; ensure test orders belong to supported countries. Only platform logistics routes can be used for online RTS packing, and packages cannot be cancelled once a waybill number has been assigned.

## FAQ

**Q: How do I know whether to use offline or online shipment declaration for an order?**

A: Call `aliexpress.asf.local.supply.shipping.service.get` first. Routes with `deliveryMode = DBS` only support offline declaration; routes with `deliveryMode = ONLINE` only support the online shipping mode.

**Q: Where does the line code for offline declaration come from?**

A: Always use the `shipmentProviderCode` returned by the route query API as the `shippingServiceCode` (batch declaration) or `serviceName` (split declaration) input. Do not hardcode line codes.

**Q: How many times can I modify an offline declared shipment?**

A: At most 2 times within 10 natural days, including changes to the waybill number and the logistics service.

**Q: When is**` carrierCode`**required?**

A: It is required when using the Seller Shipping route in offline declaration/modification, and required for virtual lines in the split declaration API.

**Q: Can I cancel an online packed package at any time?**

A: No. Cancellation via `aliexpress.asf.local.supply.platform.logistics.repack` is only possible before the waybill number is assigned; afterwards the package cannot be cancelled.

**Q: What are the limits of the package query API?**

A: It supports up to 90 days of data, a maximum of 50 packages per query, and if a time range is provided both the start time and end time must be filled in.

**Q: What must I provide when setting the unreachable preference to return?**

A: When `dealType = UNREACHABLE_RETURN`, both the return threshold amount (`returnAmount`) and its currency (`returnAmountCurrency`) are mandatory.

## Appendix: Complete Request/Response Examples

### Online RTS Packing

**Scenario description:** Pack one sub-order (quantity 1) of an overseas hosting trade order using a platform logistics route with self-delivery.

Request example — aliexpress.asf.local.supply.split.quantity.rts.pack

Response example — aliexpress.asf.local.supply.split.quantity.rts.pack

### Offline Bulk Declaration of Shipment

**Scenario description:** Declare shipment offline for a whole trade order using a DBS route and the merchant's own waybill number.

Request example — aliexpress.asf.local.supply.batch.declareship

Response example — aliexpress.asf.local.supply.batch.declareship

### Package Query

**Scenario description:** Query packages created within a time range to obtain tracking numbers and package status.

Request example — aliexpress.asf.fulfillment.package.query

Response example — aliexpress.asf.fulfillment.package.query
