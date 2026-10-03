"""Translator — normalizes data between the ML API and the core.

The translator is the ONLY layer that understands both languages:
it reads raw JSON from the gateway and produces core DTOs
(OrderEvent, commission quotes, shipping costs), and it takes
core-level commands (pause listing, push tracking) and turns them
into gateway calls.

This package implements the Port protocols defined in
``mape.core.contracts`` — the core never knows it exists.
"""

from .mercado_livre import MercadoLivreTranslator

__all__ = ["MercadoLivreTranslator"]
