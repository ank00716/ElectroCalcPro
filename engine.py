"""ElectroCalc Pro - backend entry point. Importing this module registers every calculator."""
import basic, analog, signals, digital  # noqa: F401  (side effect: register calculators)
from core import (CATEGORIES, CAT_ICON, REGISTRY, Calc, Field, Result, execute, get,
                  in_category, search)

__all__ = ["CATEGORIES", "CAT_ICON", "REGISTRY", "Calc", "Field", "Result", "execute", "get",
           "in_category", "search"]
