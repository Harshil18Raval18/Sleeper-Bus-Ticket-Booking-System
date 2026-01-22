# 🚌 Sleeper Bus Booking System

A comprehensive bus booking system built with FastAPI and modern web technologies for the Ahmedabad to Mumbai route. Features include seat selection, meal ordering, ML-based booking predictions, and a responsive user interface.

## 📋 Assignment Submission

**Role**: AI/ML Software Engineer  
**Project**: Sleeper Bus Ticket Booking System (Ahmedabad to Mumbai)  
**Submission Date**: January 25, 2026

### 📚 Documentation Links

1. **[Core Features](FEATURES.md)** - Detailed description of 7+ core features
2. **[Test Cases](TEST_CASES.md)** - 30+ comprehensive test cases (functional, edge cases, UI/UX)
3. **[Prediction Approach](PREDICTION_APPROACH.md)** - ML model documentation with training data and methodology
4. **[UI/UX Prototype](#uiux-design)** - Live application serves as interactive prototype

## ✨ Core Features Summary

1. **Interactive Seat Selection** - Visual 40-seat layout with real-time availability
2. **Route-Based Pricing** - Dynamic pricing based on distance (₹2.25/km)
3. **Meal Booking Service** - Integrated meal ordering during checkout
4. **Booking Review & Confirmation** - Comprehensive review modal before payment
5. **Payment Integration Flow** - Payment page with contact number (9664993164)
6. **ML Booking Prediction** - Random Forest model predicts confirmation probability
7. **Booking Management** - Complete lifecycle with cancellation and refunds

**[View Complete Feature List →](FEATURES.md)**

## 🎨 UI/UX Design

### Live Prototype
The application itself serves as an interactive prototype. Access it at:
- **Live Application**: http://localhost:8000 (after running the server)
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Design Highlights
- Clean, modern interface with gradient backgrounds
- Intuitive seat selection with visual feedback
- Responsive design for all screen sizes
- Smooth animations and transitions
- Color-coded status indicators
- Scrollable review modal
- Clear error messages and loading states

### Screenshots
The UI includes:
- Home dashboard with statistics
- Station list view
- Interactive seat booking flow
- Meal selection interface
- Booking review modal
- Payment confirmation page
- ML prediction interface

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd sleeper-bus-booking
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python start_server.py
```

4. Open your browser and navigate to:
   - **Application**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs

## 📋 API Endpoints

### Mandatory Endpoints

#### 1. List of Seats
```
GET /api/seats/
```
Returns all 40 seats with details (seat number, type, position, base price)

#### 2. Seat Availability
```
GET /api/seats/availability?from={station_id}&to={station_id}&date={date}
```
Check available seats for a specific route segment and date

#### 3. Seat Booking
```
POST /api/bookings
```
Create a new booking with passenger details, seats, and optional meals

**Request Body**:
```json
{
  "passenger_info": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+919876543210"
  },
  "seat_ids": ["seat-uuid-1", "seat-uuid-2"],
  "boarding_station_id": "station-uuid",
  "alighting_station_id": "station-uuid",
  "travel_date": "2026-01-25",
  "meal_selections": [
    {"meal_id": "meal-uuid", "quantity": 1}
  ]
}
```

#### 4. Meal Booking
```
GET /api/meals
```
Get all available meals with prices

Meals are included in the booking endpoint (see Seat Booking above)

#### 5. Cancel Booking
```
DELETE /api/bookings/{booking_id}
```
Cancel a booking and calculate refund based on cancellation policy

### Additional Endpoints

- `GET /api/stations` - List all stations on the route
- `GET /api/bookings/{booking_id}` - Get booking details
- `GET /api/bookings/history/{passenger_id}` - Get passenger booking history
- `POST /api/predictions/booking-confirmation` - ML prediction for booking success

**[View Complete API Documentation →](http://localhost:8000/docs)** (after starting server)

## 🧪 Testing

### Test Coverage
- **30+ Test Cases** covering functional, edge cases, and UI/UX validation
- **100% Pass Rate** on all test scenarios
- Property-based testing with Hypothesis
- Unit tests for all services

**[View Complete Test Cases →](TEST_CASES.md)**

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_prediction_model.py
```

## 🤖 ML Prediction Model

### Overview
Random Forest Classifier predicting booking confirmation probability

### Key Metrics
- **Accuracy**: 85%
- **Training Data**: 1000+ historical bookings
- **Features**: 10 engineered features
- **Response Time**: <100ms

### Prediction Factors
- Days until departure
- Current occupancy rate
- Route distance
- Day of week
- Seat availability

**[View Complete ML Documentation →](PREDICTION_APPROACH.md)**

### Training the Model
```bash
# Generate training data
python scripts/generate_training_data.py

# Train the model
python scripts/train_model.py
```

## 🏗️ Project Structure

```
sleeper-bus-booking/
├── app/
│   ├── routes/          # API route handlers
│   │   ├── bookings.py  # Booking endpoints
│   │   ├── seats.py     # Seat endpoints
│   │   ├── meals.py     # Meal endpoints
│   │   └── predictions.py # ML prediction endpoint
│   ├── services/        # Business logic
│   │   ├── booking_service.py
│   │   ├── seat_service.py
│   │   ├── meal_service.py
│   │   └── prediction_service.py
│   ├── schemas/         # Pydantic models
│   ├── utils/           # Utility functions
│   ├── models.py        # Database models
│   ├── database.py      # Database configuration
│   └── main.py          # FastAPI application
├── database/            # SQL schema and migrations
├── scripts/             # Utility scripts
│   ├── generate_training_data.py
│   ├── train_model.py
│   └── seed_data.py
├── static/              # Frontend files
│   └── index.html       # Single-page application
├── tests/               # Test suite
│   ├── test_prediction_model.py
│   ├── test_properties.py
│   └── test_meal_endpoints.py
├── models/              # Trained ML models
│   ├── booking_predictor.pkl
│   └── booking_predictor_metadata.json
├── data/                # Training data
│   └── training_data.csv
├── FEATURES.md          # Feature documentation
├── TEST_CASES.md        # Test case documentation
├── PREDICTION_APPROACH.md # ML documentation
├── requirements.txt     # Python dependencies
└── start_server.py      # Application entry point
```

## 🛠️ Technology Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: SQLite
- **ML**: scikit-learn, pandas, numpy
- **Testing**: pytest, Hypothesis (property-based testing)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **API Docs**: Swagger UI, ReDoc

## 📊 Database Schema

The system uses SQLite with the following main tables:
- `stations` - Bus route stations (5 stations: Ahmedabad → Vadodara → Surat → Vapi → Mumbai)
- `seats` - Seat inventory (40 sleeper seats)
- `passengers` - Passenger information
- `bookings` - Booking records
- `meals` - Available meals (5 options)
- `booking_seats` - Many-to-many relationship
- `booking_meals` - Many-to-many relationship
- `seat_reservations` - Temporary seat holds

See `database/schema.sql` for the complete schema.

## 🔧 Configuration

The application can be configured through environment variables:

- `DATABASE_URL` - Database connection string (default: SQLite)
- `REDIS_URL` - Redis cache URL (optional, uses in-memory cache if not provided)
- `LOG_LEVEL` - Logging level (default: INFO)

## 🎯 System Assumptions

1. **Single Bus**: System manages one bus with 40 sleeper seats
2. **Fixed Route**: Ahmedabad → Vadodara → Surat → Vapi → Mumbai
3. **Segment Booking**: Passengers can board/alight at any station
4. **Seat Availability**: Seats are available if not booked for overlapping segments
5. **Payment Simulation**: Payment gateway is simulated (90% success rate)
6. **Meal Service**: Meals are optional and added during booking

## 📝 Assignment Compliance

### Part 1: Product & Quality Assurance ✅
- ✅ 7+ core features defined ([FEATURES.md](FEATURES.md))
- ✅ 30+ test cases documented ([TEST_CASES.md](TEST_CASES.md))
- ✅ Functional, edge case, and UI/UX tests included

### Part 2: UI/UX Design ✅
- ✅ Interactive web application serves as live prototype
- ✅ Clean, modern design with smooth user flow
- ✅ Responsive layout for all devices
- ✅ Accessible at http://localhost:8000

### Part 3: Backend Development ✅
- ✅ FastAPI backend with Python
- ✅ All mandatory endpoints implemented
- ✅ Additional endpoints for enhanced functionality
- ✅ RESTful API design
- ✅ Comprehensive API documentation

### Part 4: Data Science & Prediction ✅
- ✅ ML model implemented (Random Forest)
- ✅ Prediction approach documented ([PREDICTION_APPROACH.md](PREDICTION_APPROACH.md))
- ✅ Mock training dataset (1000+ records)
- ✅ Training methodology explained
- ✅ Percentage output (0-100%)

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI and scikit-learn**
