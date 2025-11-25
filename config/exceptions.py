"""
Custom exception handler for DRF API responses
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError, APIException
from rest_framework import status
from django.http import Http404


def custom_exception_handler(exc, context):
    """
    Custom exception handler that formats all error responses consistently
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Standard error format
        custom_response_data = {
            'success': False,
            'message': '',
            'errors': {},
            'statusCode': response.status_code
        }

        # Handle different types of exceptions
        if isinstance(exc, ValidationError):
            custom_response_data['message'] = 'Validation error'
            custom_response_data['errors'] = response.data
        elif isinstance(exc, Http404):
            custom_response_data['message'] = 'Resource not found'
        elif isinstance(exc, APIException):
            custom_response_data['message'] = str(exc.detail) if hasattr(exc, 'detail') else 'API error'
            if isinstance(exc.detail, dict):
                custom_response_data['errors'] = exc.detail
        else:
            custom_response_data['message'] = 'An error occurred'

        response.data = custom_response_data

    return response


def success_response(data, message='Success', status_code=status.HTTP_200_OK):
    """
    Helper function to format success responses consistently
    """
    return {
        'success': True,
        'data': data,
        'message': message,
    }


def paginated_response(data, page, page_size, total):
    """
    Helper function to format paginated responses
    """
    return {
        'success': True,
        'data': data,
        'pagination': {
            'page': page,
            'pageSize': page_size,
            'total': total,
            'totalPages': (total + page_size - 1) // page_size,
        }
    }







