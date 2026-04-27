import requests
import base64
import json
from datetime import datetime
from django.conf import settings
import uuid


def get_mpesa_access_token():
    """Get M-Pesa access token for API authentication"""
    consumer_key = settings.MPESA_CONSUMER_KEY
    consumer_secret = settings.MPESA_CONSUMER_SECRET

    if settings.MPESA_ENVIRONMENT == 'sandbox':
        auth_url = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    else:
        auth_url = 'https://api.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'

    auth_string = f'{consumer_key}:{consumer_secret}'
    auth_bytes = auth_string.encode('utf-8')
    auth_base64 = base64.b64encode(auth_bytes).decode('utf-8')

    headers = {
        'Authorization': f'Basic {auth_base64}',
    }

    try:
        response = requests.get(auth_url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json().get('access_token')
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get M-Pesa access token: {str(e)}")


def get_request_headers():
    """Get headers for M-Pesa requests"""
    access_token = get_mpesa_access_token()
    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
    }


def initiate_mpesa_payment(phone_number, amount, order_number):
    """
    Initiate M-Pesa STK Push payment
    
    Args:
        phone_number: Customer phone number (254xxxxx or 0xxx format)
        amount: Amount to charge (integer)
        order_number: Order reference number
        
    Returns:
        Dictionary with success status and M-Pesa response data
    """
    # Normalize phone number
    if phone_number.startswith('0'):
        phone_number = '254' + phone_number[1:]

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    business_shortcode = settings.MPESA_BUSINESS_SHORTCODE
    passkey = settings.MPESA_PASSKEY

    # Generate password
    password_string = f'{business_shortcode}{passkey}{timestamp}'
    password_bytes = password_string.encode('utf-8')
    password_base64 = base64.b64encode(password_bytes).decode('utf-8')

    if settings.MPESA_ENVIRONMENT == 'sandbox':
        base_url = 'https://sandbox.safaricom.co.ke'
    else:
        base_url = 'https://api.safaricom.co.ke'

    endpoint = f'{base_url}/mpesa/stkpush/v1/processrequest'

    payload = {
        'BusinessShortCode': business_shortcode,
        'Password': password_base64,
        'Timestamp': timestamp,
        'TransactionType': 'CustomerPayBillOnline',
        'Amount': amount,
        'PartyA': phone_number,
        'PartyB': business_shortcode,
        'PhoneNumber': phone_number,
        'CallBackURL': settings.MPESA_CALLBACK_URL,
        'AccountReference': order_number,
        'TransactionDesc': f'Payment for order {order_number}',
    }

    try:
        headers = get_request_headers()
        response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
        response.raise_for_status()

        response_data = response.json()

        if response_data.get('ResponseCode') == '0':
            return {
                'success': True,
                'merchant_request_id': response_data.get('MerchantRequestID'),
                'checkout_request_id': response_data.get('CheckoutRequestID'),
                'response_code': response_data.get('ResponseCode'),
                'response_description': response_data.get('ResponseDescription'),
            }
        else:
            return {
                'success': False,
                'error_message': response_data.get('ResponseDescription', 'Unknown error'),
                'error_code': response_data.get('ResponseCode'),
            }

    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error_message': f'Request failed: {str(e)}',
        }
    except Exception as e:
        return {
            'success': False,
            'error_message': f'Error: {str(e)}',
        }


def check_payment_status(checkout_request_id):
    """
    Check the status of a M-Pesa payment
    
    Args:
        checkout_request_id: The checkout request ID from STK push
        
    Returns:
        Dictionary with payment status
    """
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    business_shortcode = settings.MPESA_BUSINESS_SHORTCODE
    passkey = settings.MPESA_PASSKEY

    # Generate password
    password_string = f'{business_shortcode}{passkey}{timestamp}'
    password_bytes = password_string.encode('utf-8')
    password_base64 = base64.b64encode(password_bytes).decode('utf-8')

    if settings.MPESA_ENVIRONMENT == 'sandbox':
        base_url = 'https://sandbox.safaricom.co.ke'
    else:
        base_url = 'https://api.safaricom.co.ke'

    endpoint = f'{base_url}/mpesa/stkpushquery/v1/query'

    payload = {
        'BusinessShortCode': business_shortcode,
        'Password': password_base64,
        'Timestamp': timestamp,
        'CheckoutRequestID': checkout_request_id,
    }

    try:
        headers = get_request_headers()
        response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
        response.raise_for_status()

        response_data = response.json()
        return response_data

    except requests.exceptions.RequestException as e:
        return {'error': str(e)}


def generate_order_number():
    """Generate a unique order number"""
    import random
    import string
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'ORD-{timestamp}-{random_suffix}'
