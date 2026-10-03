# Direct Product Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9519
- **Section**: Open Platform / Overseas Developers / Solution
- **docId**: 9519
- **Author**: 万历
- **Last modified**: 2026-09-11 11:14:21
- **Views**: 19945

---

## Overview

This solution describes how ISV/Partner integrators can manage the full product lifecycle for **AliExpress Direct (Overseas Managed Service)** stores through the AE Local open platform APIs. It covers seller channel verification, category preparation, product publishing, editing, supply price management, stock management, and onshelf/offshelf control — all under the **AE-Aliexpress-Direct-Product** API category. Upstream, the Partner obtains seller authorization and identifies the correct AE Direct channel store; downstream, published products enter the platform review pipeline and become available for sale in overseas warehouse (3PX-model) fulfillment scenarios.

> **Core APIs involved:** `global.seller.relation.query`, `aliexpress.category.tree.list`, `aliexpress.category.redefining.getchildattributesresultbypostcateidandpath`, `aliexpress.local.service.product.post`, `aliexpress.local.service.product.edit`, `aliexpress.local.service.product.query`, `aliexpress.local.service.products.list`, `aliexpress.local.service.product.status.update`, `aliexpress.local.service.product.prices.edit`, `aliexpress.local.service.product.stocks.query`, `aliexpress.local.service.product.stocks.update`

## Applicable Scope

Dimension| Scope  
---|---  
Account Type| Sellers registered on the Unified Cross-border Workbench (GSP: [http://gsp.aliexpress.com/](http://gsp.aliexpress.com/)); ISV partners holding valid service subscriptions  
Country/Region| Markets supported by the AliExpress Direct (Overseas Managed Service) business  
Business Model| AliExpress Direct / Overseas Managed Service (3PX model, overseas warehouse supply), both cross-border and local merchant identities are routed internally by the APIs  
Product Type| Products published in AE Direct (LocalService) stores  
Not Applicable| Products belonging to other business lines (querying non-AE-Direct products via `aliexpress.local.service.product.query` returns an error); sellers without a `LOCAL_SERVICE` channel store  
  
## Prerequisites

No.| Prerequisite| Verification Method  
---|---|---  
1| ISV is registered on the new open platform ([https://openservice.aliexpress.com](https://openservice.aliexpress.com)) and holds **both** API permission groups: **AE-Aliexpress-Direct-Product** and **CSP-Seller**|  Check permission group assignments in the open platform console  
2| Seller has a valid ISV service subscription; the same authorization token can be shared across AE, CSP, Miravia, Full Hosting, AE Direct Cross-border, and AE Direct Local stores per the account upgrade agreement| Verify token validity via the standard authorization flow  
3| Seller account is a Unified Cross-border Workbench seller| Call [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET) — result must be non-empty  
4| Seller has at least one AE Direct store, identified by `business_type = "LOCAL_SERVICE"` in the query result| Inspect the `business_type` field returned by [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET)  
5| Partner has obtained the target store's `channel_seller_id` and `channel` values to pass in subsequent API calls| Values come from the `global.seller.relation.query` response  
  
## Business Flow

### Business Flow Overview

> The Mermaid rendering service was unavailable; an ASCII diagram is provided as fallback.

  


### State Machine Description

Product statuses returned by `aliexpress.local.service.products.list` (including de-listing reasons and review failure reasons):

Status| Meaning| Can Transition To| Trigger  
---|---|---|---  
Draft| Product saved but not submitted| Under Review| Submit / publish via `aliexpress.local.service.product.post`  
Under Review| Product submitted and awaiting platform review| On Sale, Review Failed| Platform review process  
Review Failed| Product rejected by review (reason returned in list query)| Under Review| Fix via `aliexpress.local.service.product.edit` and re-submit  
Pending Listing| Product approved but not yet active on shelf| On Sale| Platform processing  
On Sale| Product actively listed and selling| De-listed| Offshelf via `aliexpress.local.service.product.status.update`  
De-listed| Product removed from sale (reason returned in list query)| Under Review| Onshelf via `aliexpress.local.service.product.status.update` (enters review)  
  
## API Call Chain Orchestration

> ⭐ This module is the core orchestration of the solution. All AE Direct product operations require the Partner to explicitly pass `channel_seller_id` and `channel` to target the correct LocalService store; the AE authorization token is reused directly.

### Main Flow Call Chain

  * **Step 1** : [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET) — Input: AE authorization token. Output: list of the seller's channel stores with `business_type`; confirm at least one entry with `business_type = "LOCAL_SERVICE"` and capture its `channel_seller_id`.


  * **Step 2** : aliexpress.category.tree.list — Input: target category level. Output: subcategory tree under the specified category; used to select the publishing category (may also validate seller permissions).


  * **Step 3** : aliexpress.category.redefining.getchildattributesresultbypostcateidandpath — Input: publishing category ID and optional parent attribute path. Output: child attributes, returning only brands the seller is authorized for.


  * **Step 4** : aliexpress.local.service.product.post — Input: `channel_seller_id`, `channel`, and full product payload built from Steps 2–3. Output: publish result; the product then enters the platform review process.


  * **Step 5** : [aliexpress.local.service.products.list](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST) — Input: `channel_seller_id`, `channel`, and filter criteria. Output: product list with statuses (On Sale, Pending Listing, Draft, Under Review, Review Failed, De-listed), including de-listing reasons and review failure reasons.


  * **Step 6** : aliexpress.local.service.product.query — Input: product ID of an AE Direct product. Output: full product detail (only supports AE Direct store products; other business products return an error).


  * **Step 7** : aliexpress.local.service.product.edit — Input: product ID and modified fields. Output: edit result; used to fix Review Failed products before re-submission.


  * **Step 8** : [aliexpress.local.service.product.prices.edit](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST) — Input: SKU supply price updates. Output: price update result.


  * **Step 9** : [aliexpress.local.service.product.stocks.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST) — Input: product/SKU identifiers. Output: merchant warehouse stock data — only warehouses of type `dropshipping` are returned.


  * **Step 10** : [aliexpress.local.service.product.stocks.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST) — Input: SKU stock values (partial SKU editing supported). Output: stock update result; only `dropshipping` merchant warehouses are editable.


  * **Step 11** : [aliexpress.local.service.product.status.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST) — Input: product ID and target onshelf/offshelf action. Output: **only the API call result** ; the request enters the review process and the actual final onshelf/offshelf outcome is not returned synchronously.



### Scenario Branches

Scenario| Description| Key Field Differences  
---|---|---  
New Product Publish| First-time listing of an AE Direct product| Use `aliexpress.local.service.product.post` with full product payload; product enters review  
Product Edit (fix or update)| Modify an existing product, e.g., after Review Failed| Use `aliexpress.local.service.product.edit` with product ID and changed fields  
Edit Supply Price| Update SKU-level supply price only| Use `aliexpress.local.service.product.prices.edit`; no full product payload needed  
Edit Stock| Update merchant warehouse inventory| Use `aliexpress.local.service.product.stocks.update`; only `dropshipping` warehouse type allowed; partial SKU updates supported  
Onshelf / Offshelf| Change listing status| Use `aliexpress.local.service.product.status.update`; result is asynchronous (review-based)  
  
## Business Rules

### Core Business Rules

Rule Item| Rule Description| Consequence of Violation  
---|---|---  
Dual Permission Groups| ISV must hold both **AE-Aliexpress-Direct-Product** and **CSP-Seller** permission groups| API calls are rejected due to missing permissions  
Unified Workbench Seller| The seller must be a Unified Cross-border Workbench seller; verify via `global.seller.relation.query`| If the query result is empty, none of the AE Direct Product APIs can be used  
LOCAL_SERVICE Identification| Only stores with `business_type = "LOCAL_SERVICE"` are AE Direct stores| Without this identifier, AE Direct product APIs cannot be called  
Channel Store Targeting| Every AE Direct product API call must explicitly pass `channel_seller_id` and `channel` to select the target store| The platform cannot route the request to the correct AE Direct store  
Token Reuse| If the ISV service is within its valid period, the same AE authorization token works across AE, CSP, Miravia, Full Hosting, AE Direct Cross-border, and AE Direct Local stores| No separate token is needed; data authorization follows the account upgrade agreement  
Dropshipping-Only Stock| Stock query and edit apply only to merchant warehouses of type `dropshipping`| Editing stock for other warehouse types returns an error  
Partial Stock Update| Partial SKU inventory editing is supported in `aliexpress.local.service.product.stocks.update`| Only the submitted SKUs are updated  
Asynchronous Status Change| `aliexpress.local.service.product.status.update` returns only the API call result; the request enters review| Do not treat a successful call as a confirmed onshelf/offshelf outcome; poll the product list for final status  
Product Query Scope| `aliexpress.local.service.product.query` supports only AE Direct store products| Querying products of other business types returns an error  
Internal Routing| The AE Direct Product API set serves both cross-border and local merchants; the platform internally routes to the corresponding business rules| No extra action needed from the Partner  
  
### Key Enum Value Business Rules Table

Enum Value| Meaning| Business Handling Difference| Affects Branch? (Back to API Call Chain Orchestration)  
---|---|---|---  
`business_type = "LOCAL_SERVICE"`| AE Direct (Overseas Managed) channel store| Enables all AE Direct Product API calls with this store's `channel_seller_id`| Yes — Step 1 gate  
Warehouse `type = dropshipping`| Merchant dropshipping warehouse| Only warehouse type whose stock can be queried/edited| Yes — Steps 9–10  
Product status: On Sale| Actively selling| Eligible for offshelf, price edit, stock edit| Yes — Step 5 onward  
Product status: Under Review| Awaiting platform review| No direct edit of listing status; wait for result| Yes — Step 5  
Product status: Review Failed| Rejected, reason provided| Must edit and re-submit| Yes — Step 7  
Product status: De-listed| Removed from sale, reason provided| Can re-onshelf (enters review again)| Yes — Step 11  
Product status: Draft| Not yet submitted| Submit to enter review| Yes — Step 4  
Product status: Pending Listing| Approved, awaiting activation| Await platform processing| Yes — Step 5  
  
## Special Scenarios and Exception Handling

### Seller Is Not a Unified Cross-border Workbench Seller

  * **Scenario Description:** `global.seller.relation.query` returns an empty result for the authorized seller.


  * **Handling:**


  * Do not proceed with any AE Direct Product API calls.


  * Guide the seller to complete registration on the Unified Cross-border Workbench (GSP: [http://gsp.aliexpress.com/](http://gsp.aliexpress.com/)).


  * Re-run `global.seller.relation.query` after registration to confirm the `LOCAL_SERVICE` store exists.



### No LOCAL_SERVICE Store Found

  * **Scenario Description:** The seller relation query returns stores, but none has `business_type = "LOCAL_SERVICE"`.


  * **Handling:**


  * The seller has not opened an AE Direct store; AE Direct Product APIs cannot be invoked.


  * Inform the seller to complete AE Direct (Overseas Managed Service) onboarding before integration can proceed.



### Review Failed After Publishing

  * **Scenario Description:** A published product shows status `Review Failed` in the product list query.


  * **Handling:**


  * Retrieve the review failure reason from `aliexpress.local.service.products.list` response.


  * Correct the product via `aliexpress.local.service.product.edit` and re-submit.


  * Re-poll the product list until the status transitions out of `Under Review`.



### Stock Edit Rejected

  * **Scenario Description:** `aliexpress.local.service.product.stocks.update` returns an error.


  * **Handling:**


  * Confirm the target warehouse is of type `dropshipping` (use `aliexpress.local.service.product.stocks.query` to verify which warehouses are returned).


  * Other warehouse types are not editable and will always return an error.



### Onshelf/Offshelf Outcome Uncertain

  * **Scenario Description:** `aliexpress.local.service.product.status.update` returned success, but the product status has not visibly changed.


  * **Handling:**


  * This is expected behavior: the API only confirms the call was accepted; the request enters the review pipeline.


  * Poll `aliexpress.local.service.products.list` until the product reaches the expected final status.



## Related API Index

API Name| Request Method| Brief Purpose  
---|---|---  
[global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET)| GET| **Query the seller's channel store list and identify**` LOCAL_SERVICE`**AE Direct stores**  
[ aliexpress.category.tree.list](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET)| GET| Retrieve subcategory information under a specified category (can validate seller permissions)  
[aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| GET/POST| Retrieve child attributes by publishing category ID and optional parent attribute path; only authorized brands are returned  
[aliexpress.local.service.product.post](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)| GET/POST| **Publish a new product in an AE Direct (LocalService) store**  
[ aliexpress.local.service.product.edit](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST)| GET/POST| **Edit an existing AE Direct product**  
[ aliexpress.local.service.product.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| GET/POST| **Query single AE Direct product details (AE Direct products only)**  
[ aliexpress.local.service.products.list](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)| GET/POST| **Query product list with statuses, de-listing reasons, and review failure reasons**  
[ aliexpress.local.service.product.status.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST)| GET/POST| Apply for onshelf/offshelf status change (asynchronous, review-based)  
[aliexpress.local.service.product.prices.edit](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)| GET/POST| Edit SKU supply price for AE Direct products  
[aliexpress.local.service.product.stocks.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST)| GET/POST| Query merchant warehouse stock (dropshipping warehouses only)  
[aliexpress.local.service.product.stocks.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST)| GET/POST| Edit merchant warehouse stock (dropshipping only; partial SKU supported)  
  
## Testing Flow

Step| Test Action| Verification Method  
---|---|---  
1| Call [global.seller.relation.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21387&path=global.seller.relation.query&methodType=GET) with the test seller's token| Response contains at least one store with `business_type = "LOCAL_SERVICE"`  
2| Call [aliexpress.category.tree.list](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.tree.list&methodType=GET) and [aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST) for the target category| Valid category tree and attribute data returned; only authorized brands appear  
3| Publish a test product via [aliexpress.local.service.product.post ](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)with `channel_seller_id` and `channel`| API returns success; product appears in list query with `Under Review` status  
4| Poll [aliexpress.local.service.products.list](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.products.list&methodType=GET/POST)| Product transitions to `On Sale` (or `Review Failed` with a reason)  
5| Query product detail via [aliexpress.local.service.product.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| Full detail matches the published payload  
6| Edit supply price via [aliexpress.local.service.product.prices.edit](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.prices.edit&methodType=GET/POST)| Price update confirmed in subsequent product detail query  
7| Query stock via [aliexpress.local.service.product.stocks.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.query&methodType=GET/POST), then update via [aliexpress.local.service.product.stocks.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.stocks.update&methodType=GET/POST) (including a partial-SKU case)| Only `dropshipping` warehouse data returned; updated values reflected on re-query  
8| Offshelf via [aliexpress.local.service.product.status.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.status.update&methodType=GET/POST), poll list, then onshelf again| Status transitions to `De-listed` (with reason fields) and back through review to `On Sale`  
9| Negative test: query a non-AE-Direct product via [aliexpress.local.service.product.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=21449&path=aliexpress.local.service.product.query&methodType=GET/POST)| Error returned as documented  
  
> **Note:** Ensure the test seller account has completed Unified Cross-border Workbench onboarding and holds an active AE Direct (`LOCAL_SERVICE`) store before testing. All AE Direct product operations in the test must pass the correct `channel_seller_id` and `channel`; status changes are asynchronous, so allow time for review processing when verifying results.

## FAQ

**Q: Can I use the same authorization token for AE Direct stores as for regular AE stores?**

A: Yes. If the ISV service is within its valid period, AE, CSP, Miravia, Full Hosting, AE Direct Cross-border, and AE Direct Local stores can share the same authorization token. Data authorization follows the data authorization terms in the account upgrade agreement. After a seller upgrades or newly registers and purchases a new ISV service, it applies to multiple stores and authorization still follows the original AE service market authorization flow.

**Q: How do I know which store my API call will operate on?**

A: You must explicitly pass `channel_seller_id` and `channel` in AE Direct product API calls. These values are obtained from `global.seller.relation.query`, where the AE Direct store is identified by `business_type = "LOCAL_SERVICE"`.

**Q: Why did my stock update fail?**

A: Only merchant warehouses of type `dropshipping` support inventory editing. Use `aliexpress.local.service.product.stocks.query` to confirm which warehouses are available; attempting to edit other warehouse types returns an error.

**Q: The onshelf/offshelf API returned success, but the product status has not changed. Is something wrong?**

A: No. `aliexpress.local.service.product.status.update` only returns the API call result. The request then enters the review process, and the actual final onshelf/offshelf outcome is not returned synchronously. Poll `aliexpress.local.service.products.list` to observe the final status.

**Q: Can I query products from my regular AE store using**` aliexpress.local.service.product.query`**?**

A: No. This API only supports AE Direct (LocalService) store products. Querying products of other business types will return an error.

**Q: Do the AE Direct product APIs work for both cross-border and local merchants?**

A: Yes. The same API set applies to both; the platform internally routes to the appropriate business rules based on the merchant identity.

## Appendix: Complete Request/Response Examples

### Scenario: Verify Seller AE Direct Store Access

**Scenario Description:** Confirm the authorized seller has a `LOCAL_SERVICE` AE Direct store before any product operation.

Example: global.seller.relation.query response (illustrative structure)

> (Please supplement with actual request/response examples per the official API documentation.)

### Scenario: Publish and Track a New AE Direct Product

**Scenario Description:** Publish a product into the AE Direct store and track it through review to On Sale.

**Key Differences from Previous Scenario:** Involves the AE-Aliexpress-Direct-Product category APIs with mandatory `channel_seller_id` and `channel` parameters.

Example: publish then list-query flow (illustrative structure)

> (Please supplement with actual request/response examples per the official API documentation.)

### Scenario: Edit Dropshipping Warehouse Stock (Partial SKU)

**Scenario Description:** Update stock for selected SKUs in the merchant's `dropshipping` warehouse only.

**Key Differences from Previous Scenario:** Only `dropshipping` warehouse type is editable; partial SKU submission is supported.

Example: stock query then partial update (illustrative structure)

> (Please supplement with actual request/response examples per the official API documentation.)
