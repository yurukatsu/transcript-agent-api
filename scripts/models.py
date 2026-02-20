from pydantic import BaseModel


class SecurityModel(BaseModel):
    """Securities data model for sector and code information."""

    Country: str | None = None
    RIC: str | None = None
    ISIN: str | None = None
    bbgticker: str | None = None
    GICS_SECTOR: str | None = None
    GICS_INDUSTRY_GROUP: str | None = None
    GICS_INDUSTRY: str | None = None
    GICS_SUB_INDUSTRY: str | None = None
    NAICS_CODE_LARGE: str | None = None
    NAICS_CODE_MID: str | None = None
    ID_NAICS_CODE: str | None = None
    RetailSalesFlag: str | None = None
    USISMFlag: str | None = None
    RetailSalesGICSFlag: str | None = None
    ManuNonManuGICSFlag: str | None = None
    COUNTRY_ISO: str | None = None
    BB_COUNTRY_CODE: str | None = None
