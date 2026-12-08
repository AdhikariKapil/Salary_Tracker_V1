from rest_framework import status
from rest_framework.response import Response


def success_response(
    data=None,
    message: str = "Success",
    status_code: int = status.HTTP_200_OK,
) -> Response:
    return Response(
        {
            "success": True,
            "message": message,
            "data": data if data is not None else {},
        },
        status=status_code,
    )


def paginated_success_response(
    paginator,
    serialized_data,
    message: str = "Success",
    status_code: int = status.HTTP_200_OK,
) -> Response:
    return Response(
        {
            "success": True,
            "message": message,
            "data": {
                "count": paginator.page.paginator.count,
                "next": paginator.get_next_link(),
                "previous": paginator.get_previous_link(),
                "results": serialized_data,
            },
        },
        status=status_code,
    )


def error_response(
    message: str = "An error occurred",
    errors=None,
    status_code: int = status.HTTP_400_BAD_REQUEST,
) -> Response:
    payload = {
        "success": False,
        "message": message,
        "data": errors if errors is not None else {},
    }

    return Response(payload, status=status_code)
