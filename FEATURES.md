# Core Features of Sleeper Bus Booking System

## 1. Interactive Seat Selection & Booking
**Description**: Visual seat layout with real-time availability checking
- 40 sleeper seats displayed in a 4-column grid layout
- Window seat indicators (🪟) for edge seats
- Sequential seat numbering (S1-S40)
- Color-coded availability status (Available/Selected/Booked)
- Real-time seat availability checking based on route segment
- Multiple seat selection support

**User Flow**:
1. Select boarding and alighting stations
2. Choose travel date
3. Click "Check Seat Availability"
4. View available seats in visual layout
5. Select desired seats
6. Proceed to passenger details

## 2. Route-Based Pricing System
**Description**: Dynamic pricing based on distance between stations
- Uniform pricing for all seats (no premium for window seats)
- Price calculation: Distance (km) × ₹2.25 per km
- Minimum fare: ₹100
- Automatic price calculation based on selected route segment
- Real-time price display for each seat

**Stations Covered**:
- Ahmedabad (Start - 0 km)
- Vadodara (110 km)
- Surat (263 km)
- Vapi (373 km)
- Mumbai (493 km)

## 3. Meal Booking Service
**Description**: Integrated meal ordering during ticket checkout
- Multiple meal options available
- Meal selection during booking process
- Price breakdown showing seat total and meal total separately
- Optional meal selection (can proceed without meals)

**Available Meals**:
- Veg Thali - ₹120
- Non-Veg Thali - ₹150
- Sandwich - ₹80
- Snacks Combo - ₹60
- Cold Drink - ₹40

## 4. Booking Review & Confirmation
**Description**: Comprehensive booking review before payment
- Scrollable review modal showing all booking details
- Passenger information verification
- Journey details (from/to stations, date)
- Selected seats with numbers
- Meal selections (if any)
- Total amount breakdown
- Edit option to go back and modify
- Confirm & Proceed to Payment button

**Review Details Include**:
- Passenger name, email, phone
- Travel route and date
- Seat numbers
- Meal items and quantities
- Seat total, meal total, and grand total

## 5. Payment Integration Flow
**Description**: Payment page with contact number for online payment
- Booking confirmation message with booking ID
- Total amount display in large text
- Payment contact number: 9664993164
- "Call Now" button for direct dialing
- Payment methods information (UPI, PhonePe, Google Pay, Paytm, Bank Transfer)
- View ticket details option
- Back to home navigation

## 6. Booking Confirmation Prediction (ML Feature)
**Description**: Machine learning model predicts booking confirmation probability
- Random Forest Classifier trained on historical booking data
- Predicts likelihood of booking confirmation based on:
  - Route segment (boarding and alighting stations)
  - Travel date and day of week
  - Days until departure
  - Current occupancy rate
  - Seat availability
- Outputs percentage probability (0-100%)
- Helps users make informed booking decisions

**Model Details**:
- Algorithm: Random Forest Classifier
- Training data: 1000+ historical bookings
- Features: 10+ engineered features
- Accuracy: ~85% on test data

## 7. Booking Management
**Description**: Complete booking lifecycle management
- Create new bookings with validation
- View booking details by booking ID
- Cancel bookings with refund calculation
- Booking history for passengers
- Automatic seat release on cancellation
- Transaction support for data consistency

**Cancellation Policy**:
- More than 24 hours before travel: 90% refund
- 12-24 hours before travel: 50% refund
- Less than 12 hours: No refund

## Additional Features

### 8. Real-Time Seat Availability
- Segment-based availability checking
- Prevents double booking
- Temporary seat reservations (15 minutes)
- Automatic cleanup of expired reservations

### 9. Data Validation
- Email format validation
- Phone number validation (Indian format)
- Future date validation for travel
- Station sequence validation
- Seat availability validation

### 10. Responsive User Interface
- Mobile-friendly design
- Smooth animations and transitions
- Loading states and error messages
- Intuitive navigation
- Color-coded status indicators

### 11. API Documentation
- Interactive Swagger UI at /docs
- ReDoc documentation at /redoc
- Complete endpoint documentation
- Request/response examples
- Error code documentation

### 12. Caching Layer
- In-memory caching for seat availability
- Reduces database queries
- Improves response time
- Automatic cache invalidation on booking/cancellation
