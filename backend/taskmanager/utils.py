"""
Custom exception handler and shared utilities for the Task Manager API.

Wraps DRF's default exception handler to return consistent JSON error
responses across the entire API.

Response shape (error):
  {
    "success": false,
    "status_code": 400,
    "message": "Human-readable summary",
    "errors": { ... }        # field-level errors from serializers
  }
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response


def custom_exception_handler(exc, context):
    """
    Override DRF's default exception handler to produce a consistent
    error envelope.
    """
    response = exception_handler(exc, context)

    if response is not None:
        status_code = response.status_code
        data = response.data

        # Build a normalised error payload
        errors = {}
        message = "An error occurred."

        if isinstance(data, dict):
            if "detail" in data:
                # Single detail string (e.g. 401 Unauthorized, 404 Not Found)
                message = str(data["detail"])
            else:
                # Field-level validation errors (e.g. serializer errors)
                message = "Validation failed. Please check the errors field."
                errors = {
                    field: (
                        msgs if isinstance(msgs, list) else [str(msgs)]
                    )
                    for field, msgs in data.items()
                }
        elif isinstance(data, list):
            message = " ".join(str(item) for item in data)

        response.data = {
            "success": False,
            "status_code": status_code,
            "message": message,
            "errors": errors,
        }

    return response
