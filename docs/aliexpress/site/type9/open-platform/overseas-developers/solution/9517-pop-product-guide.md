# POP Product Guide

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=9517
- **Section**: Open Platform / Overseas Developers / Solution
- **docId**: 9517
- **Author**: 万历
- **Last modified**: 2026-09-11 10:24:03
- **Views**: 77694

---

## Overview

This solution provides an end-to-end integration guide for Partners to manage POP (marketplace) products on the AliExpress Open Platform. It covers the full product lifecycle including category selection, product posting (single-step and two-step POP Choice draft workflow), product editing, online/offline status control, batch price and inventory updates, and product deletion. Upstream, Partners must complete developer registration, application approval, and seller authorization; downstream, successfully managed products become available for order fulfillment and marketing campaigns.

> **Core APIs involved:** `aliexpress.solution.product.post`, `aliexpress.offer.pop.choice.draft.post`, `aliexpress.pop.choice.product.post`, `aliexpress.solution.product.edit`, `aliexpress.solution.product.list.get`, `aliexpress.solution.product.info.get`, `aliexpress.postproduct.redefining.onlineaeproduct`, `aliexpress.postproduct.redefining.offlineaeproduct`, `aliexpress.solution.batch.product.price.update`, `aliexpress.solution.batch.product.inventory.update`, `aliexpress.solution.batch.product.delete`

## Applicable Scope

Dimension| Scope  
---|---  
Account Type| POP sellers (self-operated marketplace sellers)  
Country/Region| All regions supported by AliExpress POP and semi-managed business  
Business Model| POP product posting/editing, batch price/inventory operations  
Product Type| POP products with single or multiple SKUs, multi-language listings  
Not Applicable| Fully-managed (choice) one-stop-service products (`aliexpress.choice.product.post`), cross-border (CB) specific APIs, Dropshipper APIs  
  
## Prerequisites

No.| Prerequisite| Verification Method  
---|---|---  
1| Register as an AliExpress developer and create an application| Confirm App Key and App Secret are issued in the developer console  
2| Request and obtain API permissions for product management APIs| Verify permission status in the application management page  
3| Obtain seller authorization (access token)| Call any authorized API (e.g., `aliexpress.solution.product.list.get`) and confirm a successful response  
4| Seller has authorized product categories| Call `aliexpress.solution.seller.category.tree.query` with `filter_no_permission=true` to confirm available categories  
5| At least one freight (shipping) template exists| Call `aliexpress.freight.redefining.listfreighttemplate` and verify a non-empty template list  
  
## Business Process

### Business Process Overview

### Product Status Transitions

Status| Meaning| Can Transition To| Trigger  
---|---|---|---  
Offline (Created)| Product created but not visible to buyers| Online| Call `aliexpress.postproduct.redefining.onlineaeproduct`  
Online| Product visible and purchasable on AliExpress| Offline| Call `aliexpress.postproduct.redefining.offlineaeproduct`  
Deleted| Product permanently removed| N/A (terminal)| Call `aliexpress.solution.batch.product.delete`  
  
## API Call Chain Orchestration

> ⭐ This module is the core orchestration of the POP Product Management solution, describing the API invocation sequence and data flow from preparation through product lifecycle management.

### Main Flow Call Chain

  * **Step 1** : [aliexpress.solution.seller.category.tree.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.solution.seller.category.tree.query&methodType=GET/POST) — Pass `parent_category_id=0` to fetch level-1 categories; call recursively until `is_leaf_category=true`. Use `filter_no_permission=true` to return only authorized categories.


  * **Step 2** : [aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST) — Retrieve all attributes (SKU and general) for the selected leaf category. Attributes with `sku=true` go into `sku_attributes_list`; those with `sku=false` go into `attribute_list`.


  * **Step 3** : [aliexpress.photobank.redefining.uploadimageforsdk](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20894&path=aliexpress.photobank.redefining.uploadimageforsdk&methodType=GET/POST) — Upload product images to AliExpress Photobank. The returned URLs are used in `main_image_urls_list` and `sku_image_url`.


  * **Step 4** : [aliexpress.freight.redefining.listfreighttemplate](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.listfreighttemplate&methodType=GET/POST) — No request parameters needed. Returns all freight templates; select the appropriate `template_id` for product posting.


  * **Step 5a (Single-step posting)** : [aliexpress.solution.product.post](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST) — Submit the full product payload including subject, category, SKU info, attributes, images, freight template, and language settings. Returns `product_id`.


  * **Step 6** : [aliexpress.postproduct.redefining.onlineaeproduct](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.onlineaeproduct&methodType=GET/POST) — Bring product(s) online. Input: semicolon-separated `product_ids`.


  * **Step 7** : [aliexpress.solution.batch.product.price.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.price.update&methodType=GET/POST) — Batch update SKU prices including multi-country price configuration.


  * **Step 8** : [aliexpress.solution.batch.product.inventory.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST) — Batch update SKU inventory levels. 


  * **Step 9** : [aliexpress.postproduct.redefining.offlineaeproduct](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.offlineaeproduct&methodType=GET/POST) — Take product(s) offline. Input: semicolon-separated `product_ids`.


  * **Step 10** : [aliexpress.solution.batch.product.delete](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.delete&methodType=GET/POST) — Permanently delete product(s).
  * **Step 10** : [aliexpress.solution.product.edit](https://openservice.aliexpress.com/doc/api.htm?#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST) — Edit product.



###   


## Business Rules

### Core Business Rules

Rule Item| Rule Description| Consequence of Violation  
---|---|---  
Leaf category only| Products can only be posted under leaf categories (`is_leaf_category=true`)| Posting will fail with category error  
Required attributes| All required attributes for the selected category must be filled| Error `isv.707010019`: "Required attribute is not filled in"  
Valid attribute values| Attribute values must come from the attribute query API response| Error `isv.7010025`: "Invalid property value"  
Product posting limit| Number of published products is limited by merchant level| Error `isv.7150008`: "Maximum number of products reached"; query limit via `aliexpress.merchant.product.post.limit`  
Tax type for semi-managed| `tax_type` is required for POP Choice products; semi-managed products do not support tax-inclusive quotes| Error `isv.7CHK_TAX_TYPE_IS_NULL` or `isv.7THREE_PL_NOT_SUPPORT_CHOICE`  
Image URL accessibility| URLs in `main_image_urls_list` and `sku_image_url` must be publicly accessible or from AliExpress Photobank| Image loading failure on product page  
SKU code uniqueness| Each SKU within a product must have a unique `sku_code`| Error `200018`: SKU code conflict  
Inventory deduction strategy| Must specify `inventory_deduction_strategy` (e.g., `place_order_success`)| Order processing issues  
  
### Key Enumeration Values

Enum Value| Meaning| Business Processing Difference| Affects Branch  
---|---|---|---  
`sku=true` (attribute response)| Attribute is a SKU attribute| Must be placed in `sku_attributes_list`| Yes — determines SKU dimension structure  
`sku=false` (attribute response)| Attribute is a general attribute| Must be placed in `attribute_list`| Yes — determines product-level properties  
`customized_name=true`| Seller can define custom attribute value| Free-text allowed for `sku_attribute_value`| Yes — no need to match predefined values  
`customized_pic=true`| Seller can attach image to SKU value| `sku_image_url` field is accepted| Yes — enables variant-level images  
`price_type=absolute`| Country prices are absolute values| `multi_country_price_configuration` uses fixed prices per country| Yes — pricing strategy  
`filter_no_permission=true`| Return only authorized categories| Category tree is a subset; seller can only post in these| Yes — category selection scope  
`filter_no_permission=false`| Return full category tree| Includes unauthorized categories (for display/reminder)| Yes — UI guidance for sellers  
  
### Key Field Rules

Field| Rule  
---|---  
`aliexpress_category_id`| Must be a leaf category ID obtained via recursive `aliexpress.solution.seller.category.tree.query` calls  
`sku_info_list`| Array of SKU objects; each must include `price`, `inventory`, `sku_code`; optionally `discount_price` and `sku_attributes_list`  
`attribute_list`| Supports both AliExpress standard attributes (`attribute_name_id` \+ `attribute_value_id`) and seller-customized attributes (`attribute_name` \+ `attribute_value`)  
`language`| Top-level field indicates the original language; required even when using multi-language lists  
`multi_language_description_list`| Each entry contains `language` and `web_detail` with modular HTML content  
`freight_template_id`| Must reference an existing template from `aliexpress.freight.redefining.listfreighttemplate`  
`product_ids` (online/offline/delete)| Semicolon-separated string of product IDs (e.g., `"1005007011379841;1005007011379842"`)  
  
## Special Scenarios and Exception Handling

### Posting Limit Exceeded

  * **Scenario Description:** Seller attempts to publish more products than allowed by their merchant level.


  * **Handling:**


  * Call `aliexpress.merchant.product.post.limit` to query the current distribution restrictions before posting.


  * If error `isv.7150008` or `SELF_STRATIFICATION_MONTH_CHECK_ERROR_FOR_SUBMIT` is returned, inform the seller of their level-based limit.



### Invalid or Missing Required Attributes

  * **Scenario Description:** Product posting fails due to missing or invalid category attributes.


  * **Handling:**


  * Error `isv.707010019`: Re-query category attributes via `aliexpress.category.redefining.getchildattributesresultbypostcateidandpath` and fill all required attributes.


  * Error `isv.7010025`: The attribute value is invalid; fetch the latest attribute list and select a valid value.



### Semi-Managed (POP Choice) Tax Configuration

  * **Scenario Description:** POP Choice product posting fails due to tax type issues.


  * **Handling:**


  * Error `isv.7CHK_TAX_TYPE_IS_NULL`: Ensure `tax_type` is included in the request.


  * Error `isv.7THREE_PL_NOT_SUPPORT_CHOICE`: Semi-managed products only support tax-exclusive quotes; change the pricing mode.



### Inventory Update Failure

  * **Scenario Description:** Inventory update fails for POP Choice products.


  * **Handling:**


  * Error `200005`: Verify the product ID exists and check if the product is in a major promotion with inventory-increase-only rules.


  * Error `200011`: No JIT warehouse is configured for inventory editing; confirm warehouse setup.



### Product Group Assignment

  * **Scenario Description:** Seller wants to organize products into groups after posting.


  * **Handling:**


  * Call `aliexpress.product.productgroups.get` to retrieve available group IDs.


  * Call `aliexpress.postproduct.redefining.setgroups` to assign products. Note: a sub-group must be selected (error `30250021` if only a parent group is chosen).



## Related API Index

API Name| Method| Purpose  
---|---|---  
[aliexpress.solution.seller.category.tree.query](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.solution.seller.category.tree.query&methodType=GET/POST)| GET/POST| Query seller category tree recursively to find leaf categories  
[aliexpress.category.redefining.getchildattributesresultbypostcateidandpath](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST)| GET/POST| Get all attributes (SKU and general) for a leaf category  
[aliexpress.photobank.redefining.uploadimageforsdk](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20894&path=aliexpress.photobank.redefining.uploadimageforsdk&methodType=GET/POST)| GET/POST| Upload images to AliExpress Photobank  
[aliexpress.freight.redefining.listfreighttemplate](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20900&path=aliexpress.freight.redefining.listfreighttemplate&methodType=GET/POST)| GET/POST| List all available freight (shipping) templates  
[aliexpress.solution.product.post](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST)| GET/POST| **Post a new product (single-step)**  
[ aliexpress.solution.product.edit](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)| GET/POST| Edit an existing product  
[aliexpress.solution.product.info.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST)| GET/POST| Get single product detail  
[aliexpress.solution.product.list.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.product.list.get&methodType=GET/POST)| GET/POST| Get product list with pagination  
[aliexpress.postproduct.redefining.onlineaeproduct](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.onlineaeproduct&methodType=GET/POST)| GET/POST| **Bring product(s) online**  
[ aliexpress.postproduct.redefining.offlineaeproduct](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.offlineaeproduct&methodType=GET/POST)| GET/POST| **Take product(s) offline**  
[ aliexpress.solution.batch.product.price.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.price.update&methodType=GET/POST)| GET/POST| **Batch update product prices (including multi-country)**  
[ aliexpress.solution.batch.product.inventory.update](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST)| GET/POST| **Batch update product inventory**  
[ aliexpress.solution.batch.product.delete](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.solution.batch.product.delete&methodType=GET/POST)| GET/POST| Batch delete products  
[aliexpress.product.productgroups.get](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.product.productgroups.get&methodType=GET/POST)| GET/POST| Get product group list  
[aliexpress.postproduct.redefining.setgroups](https://openservice.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.postproduct.redefining.setgroups&methodType=GET/POST)| GET/POST| Assign products to groups  
  
## Testing Flow

Step| Test Action| Verification  
---|---|---  
1| Call `aliexpress.solution.seller.category.tree.query` with `parent_category_id=0`| Confirm level-1 categories returned with `children_category_id` and `is_leaf_category` fields  
2| Recursively query until a leaf category is found; then call attribute query API| Confirm attributes returned with `sku`, `customized_name`, `customized_pic` flags  
3| Upload a test image via `aliexpress.photobank.redefining.uploadimageforsdk`| Confirm a valid photobank URL is returned  
4| Call `aliexpress.freight.redefining.listfreighttemplate`| Confirm at least one template with `template_id`  
5| Post a single-SKU product via `aliexpress.solution.product.post`| Confirm `product_id` returned  
6| Post a multi-SKU product with `sku_attributes_list`| Confirm product created with correct SKU dimensions  
7| (POP Choice) Save draft via `aliexpress.offer.pop.choice.draft.post`, then submit via `aliexpress.pop.choice.product.post`| Confirm draft saved and product submitted successfully  
8| Bring product online via `aliexpress.postproduct.redefining.onlineaeproduct`| Confirm success response; verify product visible on storefront  
9| Update price via `aliexpress.solution.batch.product.price.update`| Confirm price change reflected via `aliexpress.solution.product.info.get`  
10| Update inventory via `aliexpress.solution.batch.product.inventory.update`| Confirm inventory change reflected  
11| Take product offline and verify| Confirm product no longer visible to buyers  
12| Delete test product via `aliexpress.solution.batch.product.delete`| Confirm deletion success  
  
> **Note:** All testing should be performed in the production sandbox environment provided by AliExpress Open Platform. Ensure test products use valid freight template IDs belonging to the authorized seller account. Clean up all test products after testing to avoid polluting the seller's product catalog.

## FAQ

**Q: How do I determine whether a category is a leaf category?**

A: In the response of `aliexpress.solution.seller.category.tree.query`, each category object contains the field `is_leaf_category`. If `true`, this category has no children and can be used for product posting. If `false`, call the API again with this category's ID as `parent_category_id` to retrieve its children.

**Q: What is the difference between**` attribute_list`**and**` sku_attributes_list`**?**

A: `attribute_list` holds general (non-variant) product properties displayed as product specifications. `sku_attributes_list` holds variant-defining attributes (e.g., Color, Size) that generate purchasable SKU combinations. The attribute query API indicates which type each attribute belongs to via the `sku` boolean flag.

**Q: Can I use my own attribute values instead of AliExpress predefined values?**

A: Yes, but only when the attribute query response indicates `customized_name=true` for that attribute. In that case, you can pass free-text values in `sku_attribute_value`. Otherwise, you must use the exact values returned by the attribute query API.

**Q: How do I handle multi-language product titles and descriptions?**

A: For single-language posting, use `subject`, `description`, and `language` fields; AliExpress will auto-translate to other languages. For multi-language posting, use `multi_language_subject_list` and `multi_language_description_list` arrays, and keep the top-level `language` field to indicate the original language.

**Q: What is the two-step POP Choice posting flow?**

A: Phase 1: Call `aliexpress.offer.pop.choice.draft.post` to save product information as a draft. Phase 2: Call `aliexpress.pop.choice.product.post` to submit the draft for publication. This flow is required for semi-managed (Choice) products and requires the `tax_type` field.

**Q: Why did I get error "You've reached the maximum number of products you can publish"?**

A: Each merchant level has a product publishing limit. Call `aliexpress.merchant.product.post.limit` to query the current restrictions. If the limit is reached, you must delete existing products or upgrade the merchant level before posting new ones.

**Q: How do I set multi-country prices?**

A: Use the `multi_country_price_configuration` object with `price_type` set to `"absolute"` and provide a `country_price_list` array. Each entry specifies `ship_to_country` and a `sku_price_by_country_list` with per-SKU prices.

## Appendix: Complete Request/Response Examples

### Scenario 1: Post a Single-SKU Product

  * **Scenario Description:** Post a product with one SKU, one language, and one SKU attribute dimension.



Request Example

### Scenario 2: Post a Multi-SKU Product

  * **Scenario Description:** Post a product with 4 SKUs defined by two dimensions (Bundle × Color).


  * **Key Differences:** `sku_info_list` contains 4 entries; each has two elements in `sku_attributes_list`.



Request Example

### Scenario 3: Edit Product with Multi-Country Pricing

  * **Scenario Description:** Edit an existing product to update SKU prices and add multi-country price configuration.


  * **Key Differences:** Requires `product_id`; includes `multi_country_price_configuration` and `marketing_images`.



Request Example

### Scenario 4: Batch Price Update

  * **Scenario Description:** Update prices for an existing product including per-country pricing.


  * **Key Differences:** Standalone batch operation; no full product payload needed.



Request Example

### Scenario 5: Batch Inventory Update

  * **Scenario Description:** Update inventory levels for specific SKUs of a product.


  * **Key Differences:** Only `inventory` and `sku_code` are needed per SKU entry.



Request Example

### Scenario 6: Online/Offline Products

  * **Scenario Description:** Bring multiple products online or take them offline in a single call.


  * **Key Differences:** Input is a semicolon-separated string of product IDs.



Request Example

### Scenario 7: Category Tree Query Response

  * **Scenario Description:** Response from `aliexpress.solution.seller.category.tree.query` showing child categories with leaf indicators and multi-language names.



Response Example

### Scenario 8: Freight Template List Response

  * **Scenario Description:** Response from `aliexpress.freight.redefining.listfreighttemplate` showing available shipping templates.



Response Example
