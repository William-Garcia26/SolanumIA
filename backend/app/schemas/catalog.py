"""Catalog response contracts independent of the final training taxonomy."""

from typing import Literal

from pydantic import BaseModel, Field

CatalogCategory = Literal["disease", "pest", "nutritional_deficiency", "healthy_leaf"]


class CatalogItem(BaseModel):
    catalog_id: str = Field(description="Stable reviewed catalog identifier.")
    category: CatalogCategory
    display_name: str = Field(description="Name approved after dataset and protocol review.")
    scientific_name: str | None = Field(
        default=None, description="Optional reviewed scientific name; never inferred from a label."
    )


class CatalogResponse(BaseModel):
    catalog_version: str = Field(description="Version of the reviewed catalog publication.")
    items: list[CatalogItem] = Field(
        description=(
            "Diseases, pests, nutritional deficiencies, and healthy-leaf entries when approved."
        )
    )
