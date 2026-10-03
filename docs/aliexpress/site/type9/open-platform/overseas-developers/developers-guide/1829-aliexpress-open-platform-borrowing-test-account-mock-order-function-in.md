# AliExpress Open Platform Borrowing Test Account & Mock Order Function Instructions

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1829
- **Section**: Open Platform / Overseas Developers / Developer's Guide
- **docId**: 1829
- **Author**: 牧友
- **Last modified**: 2025-05-09 17:46:56
- **Views**: 4406

---

一、Product Overview

Target Audience: American ISV (accounts for other countries will be available in the future), Operations, Technical Support from AliExpress

Use Cases:

· Borrowing Test Accounts: When an ISV needs to test buyer/seller accounts to experience AE platform features or debug APIs, they can borrow test accounts provided by the platform for a quick experience. This eliminates the need to register seller stores and buyer accounts using personal emails or company information by themselves, greatly improving the efficiency of ISV-platform integration.

· Mocking Orders: When an ISV is developing order management functions and needs to simulate order API debugging for fulfillment functions, they can use the borrowed test buyer/seller accounts and seller product IDs on the platform to mock an order with one click. This avoids the need to manually register buyer accounts and jump to the buyer side to place orders, enhancing the efficiency and convenience of interface integration.

二、Functional Description

2.1 Borrow test accounts

In the application details page under the section of 【Common Tools】-【Loan Test Account】, Independent Software Vendors (ISVs) can apply to borrow platform test accounts. Additionally, they can view and filter historical account application records as well as the expiration times for these accounts.

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777513136-a70c98a7-d240-4ff3-9568-f00017ab63a8.png)

Click Loan Test Account, select the country and account mode of the seller you want to borrow from, and tick the box that agrees to the account borrowing agreement to successfully apply.

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777476991-f0e86fb1-5da9-47c5-a52d-cf98260a970a.png)

After successfully applying, you can view the seller ID and buyer and seller emails, and click the buyer and seller Login button to quickly log in to the AE buyer side backend/AE seller side backend

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777431684-8c152c8b-1138-478d-9d4e-390dbb524ec7.png)

Platform rules:

· The borrowed test account is valid for 30 days. It will become invalid and cannot be used after expiration. You can apply for it again.

· You can only apply for one valid account in the same country + same account business type. If you have applied for an account and it is within the validity period, you cannot apply for it again. You can apply for an account in other countries/other business types.

· The platform will continue to expand the account pool of more countries and business types.

  


#### 2.2 ISV obtains authorization token (differentiated authorization methods)

**2.2.1** **Allow login user to authorize** ：Follow the normal merchant authorization procedure to obtain the token of the rental account, and perform subsequent operations based on the token (including but not limited to API interface function related to products, orders, and logistics)

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/95956505/1746780070684-f25a6a3d-09df-424a-a93e-581240e34b43.png)**2.2.2** **Allow binding user to authorize：** Based on the token obtained above for renting a test account, you need to log in to the merchant center of the test account to obtain the main account number of the corresponding account and add it to the authorization whitelist of the open platform backend

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/95956505/1746780508777-3f81c1bb-a006-4eee-980c-bbf1cb6fd8f6.png)

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/95956505/1746780537396-15a4de89-4ae5-4a1b-9d98-f6060ff2b389.png)

  


2.3 Mock Order

ISVs can mock to create orders in the application details page [Common Tools] - [Order Testing] to view historical order information.

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746776548423-294bbf72-75bd-4347-afa1-089344d533a6.png)

Click Create Order Testing, enter the test case, select a seller account with a valid loan period (if you have not applied for it, please borrow it in [Loan Test Account] first), enter the product ID in the selected seller's store (you are required to fill in the product ID that has been listed and in stock under the account store) and quantity, delivery countries and remarks to complete the order creation. You can invoke the test transaction API based on the order number. The order status is unpaid by default.

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777370423-985ed41f-240f-4eb7-937b-9fae90069e7f.png)

If you need payment and delivery, please click the order number to jump to the AE buyer backend order page to initiate payment and other operations

![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/41556731/1746777185284-a2b42baa-a5c0-41e9-a9bd-d419d1a34108.png)

Platform rules:The status of the created order is unpaid. If it is not paid within the time limit (normally it is 12 days), the order status will change to closed.

  


  


2.4 FAQ

· Logging into the seller account and the buyer account at the same time may cause account status conflicts. It is recommended to open incognito mode tabs to operate.

### ![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/95956505/1746780822582-fed3cbaf-5853-411d-b0ba-6bac443fab8d.png)
