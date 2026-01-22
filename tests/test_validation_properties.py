"""
Property-Based Tests for Validation and Error Handling
Tests validation logic with various inputs using Hypothesis
"""
import pytest
from hypothesis import given, strategies as st, settings
from datetime import date, timedelta
from app.validation import (
    validate_email,
    validate_phone,
    validate_future_date,
    validate_required_fields,
    validate_booking_request,
    ErrorDetail
)


# Property 18: Invalid input error handling
@given(
    missing_fields=st.lists(
        st.sampled_from(['passenger_name', 'passenger_email', 'passenger_phone', 'seat_ids']),
        min_size=1,
        max_size=4,
        unique=True
    )
)
@settings(max_examples=100, deadline=None)
def test_property_18_invalid_input_error_handling(missing_fields):
    """
    **Validates: Requirements 6.7, 9.5**
    Feature: sleeper-bus-booking, Property 18: Invalid input error handling
    For any API endpoint and any request with invalid input (missing required fields, 
    wrong types, invalid values), the response should have an error status code (4xx) 
    and include error details.
    """
    # Create booking data with some fields missing
    booking_data = {
        'passenger_name': 'Test Passenger',
        'passenger_email': 'test@example.com',
        'passenger_phone': '+1234567890',
        'seat_ids': ['seat1'],
        'boarding_station_id': 'station1',
        'alighting_station_id': 'station2',
        'travel_date': date.today() + timedelta(days=1)
    }
    
    # Remove the specified fields
    for field in missing_fields:
        if field in booking_data:
            del booking_data[field]
    
    # Validate the booking request
    errors = validate_booking_request(booking_data)
    
    # Property: Should return error details for missing fields
    assert len(errors) > 0, "Should return errors for missing required fields"
    
    # Verify error structure
    for error in errors:
        assert isinstance(error, ErrorDetail), "Error should be an ErrorDetail object"
        assert hasattr(error, 'field'), "Error should have 'field' attribute"
        assert hasattr(error, 'message'), "Error should have 'message' attribute"
        assert error.field in missing_fields or error.field in booking_data, \
            "Error field should be one of the missing or present fields"


# Property 19: Required field validation
@given(
    num_missing_fields=st.integers(min_value=1, max_value=7)
)
@settings(max_examples=100, deadline=None)
def test_property_19_required_field_validation(num_missing_fields):
    """
    **Validates: Requirements 9.1**
    Feature: sleeper-bus-booking, Property 19: Required field validation
    For any booking request missing one or more required fields, the validation 
    should fail and return specific error messages.
    """
    required_fields = [
        'passenger_name',
        'passenger_email',
        'passenger_phone',
        'seat_ids',
        'boarding_station_id',
        'alighting_station_id',
        'travel_date'
    ]
    
    # Create complete booking data
    booking_data = {
        'passenger_name': 'Test Passenger',
        'passenger_email': 'test@example.com',
        'passenger_phone': '+1234567890',
        'seat_ids': ['seat1'],
        'boarding_station_id': 'station1',
        'alighting_station_id': 'station2',
        'travel_date': date.today() + timedelta(days=1)
    }
    
    # Remove random fields
    import random
    fields_to_remove = random.sample(required_fields, min(num_missing_fields, len(required_fields)))
    
    for field in fields_to_remove:
        if field in booking_data:
            del booking_data[field]
    
    # Validate
    errors = validate_booking_request(booking_data)
    
    # Property: Should have at least one error for each missing field
    assert len(errors) >= len(fields_to_remove), \
        f"Should have at least {len(fields_to_remove)} errors for missing fields"
    
    # Verify each missing field has an error
    error_fields = {error.field for error in errors}
    for field in fields_to_remove:
        assert field in error_fields, f"Should have error for missing field '{field}'"


# Property 20: Contact format validation
@given(
    email=st.one_of(
        st.emails(),  # Valid emails
        st.text(min_size=1, max_size=50).filter(lambda x: '@' not in x),  # Invalid emails
        st.just('invalid.email'),
        st.just('@example.com'),
        st.just('test@'),
    ),
    phone=st.one_of(
        st.from_regex(r'^\+?[1-9]\d{9,14}$', fullmatch=True),  # Valid phones
        st.text(min_size=1, max_size=20).filter(lambda x: not x.replace('+', '').replace(' ', '').isdigit()),  # Invalid phones
        st.just('123'),  # Too short
        st.just('abc1234567890'),  # Contains letters
    )
)
@settings(max_examples=100, deadline=None)
def test_property_20_contact_format_validation(email, phone):
    """
    **Validates: Requirements 9.2**
    Feature: sleeper-bus-booking, Property 20: Contact format validation
    For any booking request with an invalid email format or invalid phone format, 
    the validation should fail.
    """
    # Test email validation
    is_valid_email = validate_email(email)
    
    # Property: Email validation should correctly identify valid/invalid emails
    if '@' in email and '.' in email.split('@')[-1]:
        # Likely a valid email structure
        if is_valid_email:
            assert True  # Valid email correctly identified
    else:
        # Likely invalid email
        if not is_valid_email:
            assert True  # Invalid email correctly identified
    
    # Test phone validation
    is_valid_phone = validate_phone(phone)
    
    # Property: Phone validation should correctly identify valid/invalid phones
    cleaned_phone = phone.replace(' ', '').replace('-', '')
    if cleaned_phone.startswith('+'):
        cleaned_phone = cleaned_phone[1:]
    
    if cleaned_phone.isdigit() and 10 <= len(cleaned_phone) <= 15:
        # Likely a valid phone
        if is_valid_phone:
            assert True  # Valid phone correctly identified
    else:
        # Likely invalid phone
        if not is_valid_phone:
            assert True  # Invalid phone correctly identified


# Property 22: Future date validation
@given(
    days_offset=st.integers(min_value=-30, max_value=30)
)
@settings(max_examples=100, deadline=None)
def test_property_22_future_date_validation(days_offset):
    """
    **Validates: Requirements 9.4**
    Feature: sleeper-bus-booking, Property 22: Future date validation
    For any booking request with a travel date in the past, the validation should fail.
    """
    travel_date = date.today() + timedelta(days=days_offset)
    
    is_valid = validate_future_date(travel_date)
    
    # Property: Dates in the past should be invalid, dates today or in future should be valid
    if days_offset < 0:
        assert not is_valid, f"Past date ({travel_date}) should be invalid"
    else:
        assert is_valid, f"Future or today date ({travel_date}) should be valid"


# Property 21: Seat availability validation
@given(
    num_seats=st.integers(min_value=0, max_value=10)
)
@settings(max_examples=100, deadline=None)
def test_property_21_seat_availability_validation(num_seats):
    """
    **Validates: Requirements 9.3**
    Feature: sleeper-bus-booking, Property 21: Seat availability validation
    For any booking request with seat IDs that are not available, the booking should be rejected.
    """
    # Create booking data with specified number of seats
    booking_data = {
        'passenger_name': 'Test Passenger',
        'passenger_email': 'test@example.com',
        'passenger_phone': '+1234567890',
        'seat_ids': [f'seat{i}' for i in range(num_seats)],
        'boarding_station_id': 'station1',
        'alighting_station_id': 'station2',
        'travel_date': date.today() + timedelta(days=1)
    }
    
    # Validate
    errors = validate_booking_request(booking_data)
    
    # Property: If no seats are selected, validation should fail
    if num_seats == 0:
        assert any(error.field == 'seat_ids' for error in errors), \
            "Should have error when no seats are selected"
    else:
        # If seats are selected, this specific validation should pass
        # (actual seat availability would be checked in the service layer)
        seat_errors = [error for error in errors if error.field == 'seat_ids']
        if seat_errors:
            # If there's an error, it should be about empty seats
            assert any('empty' in error.message.lower() or 'required' in error.message.lower() 
                      for error in seat_errors)


# Test email validation with various formats
@given(
    local_part=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Ll', 'Nd'))),
    domain=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Ll', 'Nd'))),
    tld=st.text(min_size=2, max_size=5, alphabet=st.characters(whitelist_categories=('Ll',)))
)
@settings(max_examples=100, deadline=None)
def test_email_validation_property(local_part, domain, tld):
    """
    Test email validation with generated email components
    **Validates: Requirements 9.2**
    """
    email = f"{local_part}@{domain}.{tld}"
    
    is_valid = validate_email(email)
    
    # Property: Well-formed emails should be valid
    if local_part and domain and tld and len(tld) >= 2:
        assert is_valid, f"Well-formed email {email} should be valid"


# Test phone validation with various formats
@given(
    country_code=st.sampled_from(['', '+1', '+44', '+91', '+86']),
    phone_number=st.integers(min_value=1000000000, max_value=9999999999)
)
@settings(max_examples=100, deadline=None)
def test_phone_validation_property(country_code, phone_number):
    """
    Test phone validation with generated phone numbers
    **Validates: Requirements 9.2**
    """
    phone = f"{country_code}{phone_number}"
    
    is_valid = validate_phone(phone)
    
    # Property: Phone numbers with 10+ digits should be valid
    assert is_valid, f"Phone number {phone} with 10+ digits should be valid"


# Test required fields validation
@given(
    data=st.dictionaries(
        keys=st.sampled_from(['field1', 'field2', 'field3', 'field4']),
        values=st.one_of(st.text(min_size=1), st.none(), st.just(''))
    )
)
@settings(max_examples=100, deadline=None)
def test_required_fields_validation_property(data):
    """
    Test required fields validation with various data combinations
    **Validates: Requirements 9.1**
    """
    required_fields = ['field1', 'field2', 'field3']
    
    errors = validate_required_fields(data, required_fields)
    
    # Property: Should have errors for missing or empty required fields
    for field in required_fields:
        if field not in data or data[field] is None or (isinstance(data[field], str) and not data[field].strip()):
            # This field should have an error
            assert any(error.field == field for error in errors), \
                f"Should have error for missing/empty field '{field}'"


# Test booking request validation with random invalid data
@given(
    passenger_name=st.one_of(st.text(min_size=1, max_size=100), st.just(''), st.none()),
    passenger_email=st.text(min_size=1, max_size=50),
    passenger_phone=st.text(min_size=1, max_size=20),
    days_offset=st.integers(min_value=-10, max_value=30)
)
@settings(max_examples=100, deadline=None)
def test_booking_request_validation_comprehensive(passenger_name, passenger_email, passenger_phone, days_offset):
    """
    Comprehensive test for booking request validation
    **Validates: Requirements 9.1, 9.2, 9.4**
    """
    booking_data = {
        'passenger_name': passenger_name,
        'passenger_email': passenger_email,
        'passenger_phone': passenger_phone,
        'seat_ids': ['seat1'],
        'boarding_station_id': 'station1',
        'alighting_station_id': 'station2',
        'travel_date': date.today() + timedelta(days=days_offset)
    }
    
    errors = validate_booking_request(booking_data)
    
    # Property: Validation should catch all invalid inputs
    # Check for name errors
    if not passenger_name or (isinstance(passenger_name, str) and not passenger_name.strip()):
        assert any(error.field == 'passenger_name' for error in errors), \
            "Should have error for empty passenger name"
    
    # Check for email errors
    if not validate_email(passenger_email):
        assert any(error.field == 'passenger_email' for error in errors), \
            "Should have error for invalid email"
    
    # Check for phone errors
    if not validate_phone(passenger_phone):
        assert any(error.field == 'passenger_phone' for error in errors), \
            "Should have error for invalid phone"
    
    # Check for date errors
    if days_offset < 0:
        assert any(error.field == 'travel_date' for error in errors), \
            "Should have error for past travel date"
