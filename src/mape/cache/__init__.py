"""The cache package — the memory pads that let the system scale.

It answers: "without I/O, reading what was read 2 minutes ago"
    (product_cache.py)   the LRU hot cache
    (singleflight.py)    pure per-key coalescing
"""
