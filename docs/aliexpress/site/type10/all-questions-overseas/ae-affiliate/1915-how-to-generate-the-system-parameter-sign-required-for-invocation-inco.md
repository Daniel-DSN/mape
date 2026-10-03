# How to Generate the System Parameter Sign Required for Invocation (IncompleteSignature Error Solutions)

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1915
- **Section**: All Questions (overseas) / AE-Affiliate
- **docId**: 1915
- **Author**: WB774137
- **Last modified**: 2025-06-13 10:27:46
- **Views**: 1079

---

Open Platform Sign Generation Tutorial: Signature algorithm https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386 

  


Solutions:

● If the API platform returns IncompleteSignature, usually there is a problem with the method of generating Sign. Please check:

○ Do not escape (Encode) the request parameters and they can be passed directly.

○ Generate Sign according to the steps of the open platform mentioned above.

---

## 中文原文

Open Platform Sign Generation Tutorial: Signature algorithm https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193531.0.0.35f53b53m2DcVg&nodeId=27493&docId=118729#/?docId=1386

  


Solutions:

● If the API platform returns IncompleteSignature, usually there is a problem with the method of generating Sign. Please check:

○ Do not escape (Encode) the request parameters and they can be passed directly.

○ Generate Sign according to the steps of the open platform mentioned above.
