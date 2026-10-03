# Shipping Validation Error

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1383
- **Section**: Open Platform / Overseas Developers / FAQ / Logistic Services
- **docId**: 1383
- **Author**: WB01077531
- **Last modified**: 2023-08-15 16:20:00
- **Views**: 1686

---

# **Shipping Validation Error**

As it was mentioned in the article regarding [authorised carriers](https://open.aliexpress.com/doc/doc.htm?spm=a2o9m.11193494.0.0.f9b52b90UPgHRW&nodeId=27493&docId=118729#/?docId=1333) there are some fields are used to validate shipping requests. Those fields may cause some errors in specific cases that could negatively affect sellers in any of the following cases:

  1. **Carrier does not exist:** If the parcel is going to be shipped with a carrier that is not authorised for a given seller or it has not been registered intro our platform.



  1. **Invalid tracking number:** A given carrier for a specific country/region has an specific tracking number format assigned. Therefore, if by any circumstance an unexpected tracking format is provided, it would be considered invalid despite belonging to an existing service provider.



If the order is not shipped on time or the progress is not synchronized with the platform the buyer will be refunded, regardless of the actual state of the order. Since these situations could potentially disrupt normal operations we recommend to follow this guideline:

1\. Query authorised carriers using this [API](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=20892&path=aliexpress.logistics.redefining.listlogisticsservice&methodType=GET/POST) and store those service providers that follow this name pattern ** _"OTHER_XX_LOCAL"_** where XX is the ISO code of the country of the order. Alternatively, if the parcel is going to cross the border to other country the carrier ** _"OTHER_XX_OVERSEAS"_** should be used. The internal carrier ** _"other"_** is the combination of the previous providers.

2\. Non official carriers require "tracking_website" so that buyers can follow the progress of their parcels. It is not necessary to add a tracking url for other services because they are already integrated with AliExpress and we can automatically show updated information to buyers.

3\. Add a retry strategy for any error of the API [aliexpress.solution.order.fulfill](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4c9c4bd6mLyMmC#/api?cid=21098&path=aliexpress.solution.order.fulfill&methodType=GET/POST) taking into account the two previous steps.

If the problem still persists after applying the recommended strategy, please contact the technical support to further investigate and solve the problem.
