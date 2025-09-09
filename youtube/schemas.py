from typing import Optional

from authentication.schemas.user_profile import UserProfileModelSchema
from company.schemas.company import CompanyModelSchema
from ninja import Schema


class MyNetworkOut(Schema):
    company: CompanyModelSchema
    risk: Optional[float]
    form_type: Optional[str]
    sent_by: UserProfileModelSchema
    last_update: Optional[str]
    new_status: Optional[str]
    associated_companies: bool
    business_status: Optional[str] = None
    business_status_code: Optional[str] = None


class MyNetworkOrderBy(Schema):
    order_by: Optional[str] = "evaluated_company__name"
