"""Product Designer — transforms supplier catalog data into optimized listings.

The designer takes a supplier's raw product data (title, description,
images, dimensions, cost) and models it into a marketplace-ready
listing that is:
- SEO-optimized for the target marketplace's ranking factors
- Priced by the core's formula (minimum_viable_price)
- Structured with the right category, attributes and keywords

The designer is a CREATIVE component — it generates content, not
verdicts. The core still judges the economics. The designer feeds
the pipeline's PRICED stage with the listing it designed.

Future: the ContentGenerator Port allows swapping in an LLM to
write descriptions — the core and the designer both stay pure.
"""

from .listing_builder import ListingBuilder, ListingSpec, SupplierProduct

__all__ = ["ListingBuilder", "ListingSpec", "SupplierProduct"]
