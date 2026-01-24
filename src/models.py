from typing import List, Optional

from pydantic import BaseModel, Field, computed_field


class APIStatus(BaseModel):
    """Maps the 'result' section within 'outResponse'"""

    description: str = Field(alias="desRdo")
    code: str = Field(alias="codRdo")
    result_type: str = Field(alias="rdo")


class OutResponse(BaseModel):
    """Maps the 'outResponse' object"""

    result: APIStatus


class SearchResultItem(BaseModel):
    """Maps each item in the 'data' list"""

    redirect_url: str = Field(alias="urlRedireccion")

    @computed_field
    @property
    def company_id(self) -> str:
        """Automatically extracts the ID: '...id=XYZ' -> 'XYZ'"""
        return self.redirect_url.split("id=")[-1]


class SearchResponse(BaseModel):
    """Full structure for the search API response"""

    out_response: OutResponse = Field(alias="outResponse")
    data: List[SearchResultItem] = Field(default_factory=list)

    @property
    def first_company_id(self) -> Optional[str]:
        """Helper to safely get the ID of the first result"""
        if self.data:
            return self.data[0].company_id
        return None
