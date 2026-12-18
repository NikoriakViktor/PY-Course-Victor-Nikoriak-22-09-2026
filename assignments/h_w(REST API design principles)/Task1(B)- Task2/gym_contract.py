from api_contract import endpoint, check_contract, print_report

MY_CONTRACT = [
    endpoint(
        "GET", "/members",
        summary="List all gym members.",
        statuses=(200,), query=("page",), default_sort="id"
    ),
    endpoint(
        "GET", "/members/{member_id}",
        summary="Get a gym member by ID.",
        statuses=(200, 404)
    ),
    endpoint(
        "POST", "/members",
        summary="Create a new gym member.",
        statuses=(201, 400), headers=("Location",), request_body=True
    ),
    endpoint(
        "PATCH", "/members/{member_id}",
        summary="Partially update a gym member.",
        statuses=(200, 400, 404), request_body=True
    ),


    endpoint(
        "GET", "/memberships",
        summary="List all memberships.",
        statuses=(200,), query=("page",), default_sort="id"
    ),
    endpoint(
        "POST", "/memberships",
        summary="Create a new membership.",
        statuses=(201, 400), headers=("Location",), request_body=True
    ),


    endpoint(
        "GET", "/training_sessions",
        summary="List all gym training sessions.",
        statuses=(200,), query=("page", "date", "type"), default_sort="id"
    ),
    endpoint(
        "POST", "/training_sessions",
        summary="Create a new training session.",
        statuses=(201, 400), headers=("Location",), request_body=True
    ),


    endpoint(
        "GET", "/training_sessions/{training_session_id}/bookings",
        summary="List bookings for a training session.",
        statuses=(200, 404), query=("page",), default_sort="id"
    ),
    endpoint(
        "POST", "/training_sessions/{training_session_id}/bookings",
        summary="Create a booking for a training session.",
        statuses=(201, 400, 404), headers=("Location",), request_body=True
    ),
]

print_report("Gym API", MY_CONTRACT)
