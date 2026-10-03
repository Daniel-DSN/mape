# API endpoint URLs

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1388
- **Section**: Open Platform / Affiliate Developers / How to Invoke API / Call API with HTTP request
- **docId**: 1388
- **Author**: 谚音
- **Last modified**: 2024-05-07 15:44:55
- **Views**: 8907

---

Aliexpress Open Platform provides an online production environment. The data under the production environment are all true online data, providing limited times and authority of interface calling. The production environment shares data with the online system, and the true data of an online shop are directly influenced by the interface for writing class, so you must operate with caution.

  


Currently, all interfaces are divided into two categories: **System interfaces** and **Business interfaces**. And you need to choose the correct endponint to use for each type API.

  


**System interfaces** : Authorization relative APIs under 'System Tool' in the API documentation.

**Business interfaces** : All other APIs except system APIs which mentioned above.

  


1.For those business APIs: https://api-sg.aliexpress.com/sync?method={api_path}&{query}

2.For those system APIs: https://api-sg.aliexpress.com/rest{api_path}?{query}

  


### Notes:

  1. {api_path} means the path of the specific API，{query} means the [calling parameters](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.628459b2pdm9Xj&nodeId=27493&docId=118729#/?docId=1368).
  2. Here to see the detail [HTTP request sample](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.628459b2pdm9Xj&nodeId=27493&docId=118729#/?docId=1366).

---

## 中文原文

Aliexpress Open Platform provides an online production environment. The data under the production environment are all true online data, providing limited times and authority of interface calling. The production environment shares data with the online system, and the true data of an online shop are directly influenced by the interface for writing class, so you must operate with caution.

  


Currently, all interfaces are divided into two categories: **System interfaces** and **Business interfaces**. And you need to choose the correct endponint to use for each type API.

  


**System interfaces** : Authorization relative APIs under 'System Tool' in the API documentation.

**Business interfaces** : All other APIs except system APIs which mentioned above.

  


1.For those business APIs: https://api-sg.aliexpress.com/sync?method={api_path}&{query}

2.For those system APIs: https://api-sg.aliexpress.com/rest{api_path}?{query}

  


### Notes:

  1. {api_path} means the path of the specific API，{query} means the [calling parameters](https://open.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.6c4e7dc9gGI1Ja&nodeId=27493&docId=118729#/?docId=744).
  2. Here to see the detail [HTTP request sample](https://open.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.3eb57dc9XYvS55&nodeId=27493&docId=118729#/?docId=742).
