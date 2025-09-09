from asgiref.sync import sync_to_async
from authentication.process.user import get_user_selected_company
from authentication.schemas.user_profile import UserProfileModelSchema
from company.schemas.company import CompanyModelSchema
from django.db.models import (
    BooleanField,
    Case,
    CharField,
    OuterRef,
    Q,
    Subquery,
    Value,
    When,
)
from django.http import Http404
from due_diligence.models.due_diligence import DueDiligence
from due_diligence.process.due_diligence_handler import DueDiligenceHandler
from due_diligence.schemas_due_diligence.filters import DueDiligenceFilterSchema
from filters.process.filters_process import FiltersUtils
from network.schemas import MyNetworkOut
from ninja import Query
from ninja.errors import HttpError
from onboarding.models import Observations
from partners.models.partners import Partner
from utils.adapters import retrieve_objects
from utils.order_by import set_order_by
from utils.translations import company_category_translation


class NetworkRiskHandler(DueDiligenceHandler, FiltersUtils):
    async def get_network_risk_logic(self, request, order_by, filters: DueDiligenceFilterSchema = Query(...)):  # noqa: B008
        user = request.auth.user if request.auth else request.user
        user_selected_company = await get_user_selected_company(user)

        if not user.is_head():
            raise Http404("User does not have permission to view risks.")

        child_companies = Partner.objects.filter(parent_company=user_selected_company).values_list("child_company_id", flat=True)

        latest_due_diligence_company_subquery = (
            DueDiligence.objects.filter(
                evaluating_company=user_selected_company,
                evaluated_company=OuterRef("evaluated_company"),
                evaluated_person__isnull=True,
                category=OuterRef("category"),
                date_finished__isnull=False,
            )
            .exclude(status=DueDiligence.ANNULLED)
            .order_by("-date_finished")
            .values("date_finished")[:1]
        )

        # Último Due Diligence por persona evaluada
        latest_due_diligence_person_subquery = (
            DueDiligence.objects.filter(
                evaluating_company=user_selected_company,
                evaluated_person=OuterRef("evaluated_person"),
                evaluated_company__isnull=True,
                category=OuterRef("category"),
                date_finished__isnull=False,
            )
            .exclude(status=DueDiligence.ANNULLED)
            .order_by("-date_finished")
            .values("date_finished")[:1]
        )

        annotations = {
            "associated_companies": Case(
                When(evaluated_company_id__in=child_companies, then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        }
        latest_observation_subquery = Observations.objects.filter(due_diligence=OuterRef("pk")).order_by("-created_at").values("status")[:1]
        annotations["business_status"] = Subquery(latest_observation_subquery, output_field=CharField())
        annotations["business_status_code"] = Case(
            When(business_status="pending", then=Value("PD")),
            When(business_status="approved", then=Value("AP")),
            When(business_status="rejected", then=Value("RJ")),
            default=Value("NA"),
            output_field=CharField(),
        )

        order_by, annotations = await set_order_by(order_by, user, annotations)

        due_diligences_with_finished_date = await retrieve_objects(
            DueDiligence,
            filters=Q(
                Q(evaluated_company__isnull=False, date_finished=Subquery(latest_due_diligence_company_subquery))
                | Q(evaluated_person__isnull=False, date_finished=Subquery(latest_due_diligence_person_subquery))
            ),
            select_related=[
                "evaluated_company",
                "evaluated_company__document_type",
                "evaluated_company__document_type__country",
                "company_category",
                "head",
                "evaluated_person",
            ],
            prefetch_related=[
                "evaluated_person__document_type",
                "evaluated_person__document_type__country",
            ],
            annotations=annotations,
            as_queryset=True,
            slaced=False,
        )

        combined_results = await self.combine_results(due_diligences_with_finished_date)
        combined_results = await self.process_filters(filters, combined_results)
        combined_results = combined_results.order_by(*order_by)

        if not await sync_to_async(combined_results.exists)():
            raise HttpError(status_code=404, message="No due diligence were found.")

        result = []
        for dd in await sync_to_async(list)(combined_results):
            translated_company_category = ""
            if dd.company_category:
                translated_company_category = await company_category_translation(dd.company_category, user.language)

            person = None
            if dd.evaluated_person:
                person = CompanyModelSchema(
                    id=dd.evaluated_person.id,
                    name=dd.evaluated_person.last_name,  # Name actua como apellido
                    fantasy_name=dd.evaluated_person.first_name,  # Fantasy name actua como nombre
                    contact_email=dd.evaluated_person.email,
                    phone_number=dd.evaluated_person.phone_number,
                    document_number=dd.evaluated_person.document_number,
                    document_type=dd.evaluated_person.document_type,
                    is_person=True,
                )

            result.append(
                MyNetworkOut(
                    company=person or dd.evaluated_company,
                    risk=dd.risk,
                    form_type=translated_company_category or dd.company_category.name,
                    associated_companies=dd.associated_companies,
                    sent_by=UserProfileModelSchema.from_orm(dd.head),
                    new_status=dd.new_status,
                    old_status=dd.old_status,
                    business_status=dd.business_status,
                    business_status_code=dd.business_status_code,
                    last_update=str(dd.last_update),
                )
            )

        return result
