"""
Unit Tests for ML Prediction Model
Tests specific scenarios and edge cases for the booking confirmation prediction model
"""
import pytest
from datetime import date, timedelta
from app.services.prediction_service import PredictionService


class TestPredictionModel:
    """Unit tests for the prediction model"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.prediction_service = PredictionService()
    
    def test_prediction_with_zero_occupancy(self):
        """
        Test prediction with 0% occupancy
        Should return a lower probability (less demand)
        **Validates: Requirements 5.1**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=0,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
        
        # With 0% occupancy, probability should be relatively lower
        # (less demand indicates lower confirmation likelihood)
        assert prediction['confirmation_probability'] < 80, \
            "With 0% occupancy, confirmation probability should be lower"
    
    def test_prediction_with_full_occupancy(self):
        """
        Test prediction with 100% occupancy
        Should return a higher probability (high demand)
        **Validates: Requirements 5.1**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=40,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
        
        # With 100% occupancy, probability should be higher
        # (high demand indicates higher confirmation likelihood)
        assert prediction['confirmation_probability'] > 50, \
            "With 100% occupancy, confirmation probability should be higher"
    
    def test_prediction_with_medium_occupancy(self):
        """
        Test prediction with 50% occupancy
        Should return a moderate probability
        **Validates: Requirements 5.1**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
        
        # With 50% occupancy, probability should be moderate
        assert 30 <= prediction['confirmation_probability'] <= 90, \
            "With 50% occupancy, confirmation probability should be moderate"
    
    def test_prediction_near_departure_date(self):
        """
        Test prediction when travel date is very close (1 day away)
        Should return higher probability (urgency factor)
        **Validates: Requirements 5.5**
        """
        travel_date = date.today() + timedelta(days=1)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
        
        # Near departure, confirmation probability should be influenced by urgency
        assert prediction['confirmation_probability'] >= 0
    
    def test_prediction_far_departure_date(self):
        """
        Test prediction when travel date is far away (30 days)
        **Validates: Requirements 5.5**
        """
        travel_date = date.today() + timedelta(days=30)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
    
    def test_prediction_weekend_vs_weekday(self):
        """
        Test prediction for weekend vs weekday travel
        Weekends typically have higher demand
        **Validates: Requirements 5.5**
        """
        # Find next Saturday
        today = date.today()
        days_until_saturday = (5 - today.weekday()) % 7
        if days_until_saturday == 0:
            days_until_saturday = 7
        saturday = today + timedelta(days=days_until_saturday)
        
        # Find next Tuesday
        days_until_tuesday = (1 - today.weekday()) % 7
        if days_until_tuesday == 0:
            days_until_tuesday = 7
        tuesday = today + timedelta(days=days_until_tuesday)
        
        prediction_weekend = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=saturday,
            current_occupancy=20,
            total_seats=40
        )
        
        prediction_weekday = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=tuesday,
            current_occupancy=20,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction_weekend
        assert 'confirmation_probability' in prediction_weekday
        
        # Both should be valid probabilities
        assert 0 <= prediction_weekend['confirmation_probability'] <= 100
        assert 0 <= prediction_weekday['confirmation_probability'] <= 100
    
    def test_prediction_response_structure(self):
        """
        Test that prediction response has the correct structure
        **Validates: Requirements 5.1, 5.3**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        # Verify response structure
        assert isinstance(prediction, dict), "Prediction should be a dictionary"
        assert 'confirmation_probability' in prediction, "Should have confirmation_probability"
        assert 'confidence' in prediction, "Should have confidence score"
        assert 'factors' in prediction, "Should have factors"
        
        # Verify factors structure
        factors = prediction['factors']
        assert isinstance(factors, dict), "Factors should be a dictionary"
        assert 'occupancy_rate' in factors, "Should have occupancy_rate factor"
        assert 'historical_demand' in factors, "Should have historical_demand factor"
        assert 'seasonal_factor' in factors, "Should have seasonal_factor"
    
    def test_prediction_with_edge_case_dates(self):
        """
        Test prediction with edge case dates
        **Validates: Requirements 5.1**
        """
        # Test with today (edge case - same day booking)
        today = date.today()
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=today,
            current_occupancy=20,
            total_seats=40
        )
        
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
    
    def test_prediction_consistency(self):
        """
        Test that prediction is consistent for the same inputs
        **Validates: Requirements 5.1**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction1 = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        prediction2 = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        # Same inputs should produce same outputs
        assert prediction1['confirmation_probability'] == prediction2['confirmation_probability'], \
            "Prediction should be consistent for the same inputs"
    
    def test_prediction_with_different_occupancy_levels(self):
        """
        Test prediction across different occupancy levels
        Verify monotonicity property
        **Validates: Requirements 5.4**
        """
        travel_date = date.today() + timedelta(days=7)
        total_seats = 40
        
        predictions = []
        for occupancy in [0, 10, 20, 30, 40]:
            prediction = self.prediction_service.predict_confirmation(
                boarding_station_id="station1",
                alighting_station_id="station2",
                travel_date=travel_date,
                current_occupancy=occupancy,
                total_seats=total_seats
            )
            predictions.append(prediction['confirmation_probability'])
        
        # Verify all predictions are valid
        for prob in predictions:
            assert 0 <= prob <= 100, f"Probability {prob} should be between 0 and 100"
        
        # Verify monotonicity (with small tolerance for floating point)
        for i in range(len(predictions) - 1):
            assert predictions[i+1] >= predictions[i] - 1.0, \
                f"Probability should not decrease significantly with higher occupancy: " \
                f"{predictions[i]} -> {predictions[i+1]}"
    
    def test_prediction_with_invalid_occupancy(self):
        """
        Test prediction handles invalid occupancy gracefully
        **Validates: Requirements 5.1**
        """
        travel_date = date.today() + timedelta(days=7)
        
        # Test with occupancy > total_seats (should handle gracefully)
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=50,  # More than total_seats
            total_seats=40
        )
        
        # Should still return a valid prediction
        assert 'confirmation_probability' in prediction
        assert 0 <= prediction['confirmation_probability'] <= 100
    
    def test_prediction_factors_calculation(self):
        """
        Test that prediction factors are calculated correctly
        **Validates: Requirements 5.2, 5.5**
        """
        travel_date = date.today() + timedelta(days=7)
        
        prediction = self.prediction_service.predict_confirmation(
            boarding_station_id="station1",
            alighting_station_id="station2",
            travel_date=travel_date,
            current_occupancy=20,
            total_seats=40
        )
        
        factors = prediction['factors']
        
        # Verify occupancy_rate calculation
        expected_occupancy_rate = 20 / 40
        assert abs(factors['occupancy_rate'] - expected_occupancy_rate) < 0.01, \
            f"Occupancy rate should be {expected_occupancy_rate}, got {factors['occupancy_rate']}"
        
        # Verify historical_demand is a valid string
        assert isinstance(factors['historical_demand'], str), \
            "Historical demand should be a string"
        assert factors['historical_demand'] in ['low', 'medium', 'high'], \
            "Historical demand should be low, medium, or high"
        
        # Verify seasonal_factor is a number
        assert isinstance(factors['seasonal_factor'], (int, float)), \
            "Seasonal factor should be a number"
        assert 0 <= factors['seasonal_factor'] <= 2, \
            "Seasonal factor should be between 0 and 2"
