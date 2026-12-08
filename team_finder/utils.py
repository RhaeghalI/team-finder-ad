from django.core.paginator import Paginator

ITEMS_PER_PAGE = 12
FIRST_PAGE = 1


def paginate(request, queryset):
    return Paginator(queryset, ITEMS_PER_PAGE).get_page(
        request.GET.get("page", FIRST_PAGE)
    )
