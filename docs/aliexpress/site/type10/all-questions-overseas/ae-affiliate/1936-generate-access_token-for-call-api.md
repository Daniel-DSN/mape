# Generate access_token for call API

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1936
- **Section**: All Questions (overseas) / AE-Affiliate
- **docId**: 1936
- **Author**: WB774137
- **Last modified**: 2025-06-13 10:25:57
- **Views**: 12760

---

Please view **HTTP request sample: Case 2: System Interfaces** at [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1385](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1385)

For you need token, **API endpoint URLs** should be 

2.For those system APIs: https://api-sg.aliexpress.com/rest{api_path}?{query}

as shown at [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1388](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1388)

  


**How to Generate the System Parameter Sign Required for Invocation (IncompleteSignature Error Solutions)**

Open Platform Sign Generation Tutorial: Signature algorithm [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386)

  


Solutions:

If the API platform returns IncompleteSignature, usually there is a problem with the method of generating Sign. Please check:

Do not escape (Encode) the request parameters and they can be passed directly.

Generate Sign according to the steps of the open platform mentioned above.

---

## 中文原文

Please view **HTTP request sample: Case 2: System Interfaces** at [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1385](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1385)

For you need token, **API endpoint URLs** should be

2.For those system APIs: https://api-sg.aliexpress.com/rest{api_path}?{query}

as shown at [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1388](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.75793b53HYbJCm&nodeId=27493&docId=118729#/?docId=1388)

  


**How to Generate the System Parameter Sign Required for Invocation (IncompleteSignature Error Solutions)**

Open Platform Sign Generation Tutorial: Signature algorithm [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386)

  


Solutions:

If the API platform returns IncompleteSignature, usually there is a problem with the method of generating Sign. Please check:

Do not escape (Encode) the request parameters and they can be passed directly.

Generate Sign according to the steps of the open platform mentioned above.
