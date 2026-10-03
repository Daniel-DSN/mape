# Configure seller authorization

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1365
- **Section**: Open Platform / Overseas Developers / Developer's Guide / Seller Authorization
- **docId**: 1365
- **Author**: WB01077531
- **Last modified**: 2024-03-29 15:40:09
- **Views**: 20695

---

If your application needs to access Aliexpress sellers’ business data, your application needs to get the authorization from sellers, and you need to guide them to complete the flow of “using Aliexpress seller account to log in and authorize”.

  


## **Authorization strategy**

Aliexpress Open Platform uses OAuth 2.0 protocol for user authentication and provides different authorization strategies for different application categories, which are pre-defined for the application category that your application belongs to. 

  


You can view the detailed authorization strategy for your application on the top section of the **Auth Management** page, including the following information:

  1. Authorized Policy: The overall strategy for your application
  2. Access Token Duration: The validity duration of the access token for your application
  3. Refresh Token Duration: The validity duration of the refresh token (for details, refer to the [OAuth Documentation](https://auth0.com/learn/refresh-tokens/))
  4. Authorized Page: Whether the authorization page is displayed (Show Auth Page by default)
  5. Authorized Agreement: The OAuth2.0 authorization type
  6. Authorized User Limit: The maximum number of sellers who can authorize the application



  


### **Next step**

Follow the instructions in this documentation to complete seller authorization: [Seller Authorization Introduction](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3d2259b2zcj79W&nodeId=27493&docId=118729#/?docId=1364).
