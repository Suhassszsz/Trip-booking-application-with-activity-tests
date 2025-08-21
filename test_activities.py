import asyncio
import pytest
from unittest.mock import patch, MagicMock

from activities import (
    book_car,
    book_hotel,
    book_flight,
    undo_book_car,
    undo_book_hotel,
    undo_book_flight,
)
from shared import BookVacationInput


sample_input = BookVacationInput(
    book_car_id="car123",
    book_hotel_id="hotel123",
    book_flight_id="flight123",
    attempts=0,
    book_user_id="user123"
)

@pytest.mark.asyncio
async def test_book_car():
    result = await book_car(sample_input)
    assert result == "car123"

@pytest.mark.asyncio
async def test_book_flight():
    result = await book_flight(sample_input)
    assert result == "flight123"

@pytest.mark.asyncio
async def test_book_hotel_success():
    mock_info = MagicMock()
    mock_info.attempt = 2  

    with patch("activities.activity.info", return_value=mock_info), \
         patch("activities.activity.heartbeat") as mock_heartbeat:
        result = await book_hotel(sample_input)
        assert result == "hotel123"
        mock_heartbeat.assert_not_called()

@pytest.mark.asyncio
async def test_book_hotel_failure_invalid():
    mock_info = MagicMock()
    mock_info.attempt = 2
    invalid_input = BookVacationInput(
        book_car_id="car123",
        book_hotel_id="invalid_hotel",
        book_flight_id="flight123",
        attempts=0,
        book_user_id="user123"
    )

    with patch("activities.activity.info", return_value=mock_info):
        with pytest.raises(ValueError) as exc:
            await book_hotel(invalid_input)
        assert "Invalid hotel booking" in str(exc.value)

@pytest.mark.asyncio
async def test_book_hotel_retry_logic():
    
    mock_info = MagicMock()
    mock_info.attempt = 1

    with patch("activities.activity.info", return_value=mock_info), \
         patch("activities.activity.heartbeat") as mock_heartbeat:
        with pytest.raises(RuntimeError) as exc:
            await book_hotel(sample_input)
        assert "Hotel service is down" in str(exc.value)
        mock_heartbeat.assert_called_once()

@pytest.mark.asyncio
async def test_undo_book_car():
    result = await undo_book_car(sample_input)
    assert result == "car123"

@pytest.mark.asyncio
async def test_undo_book_hotel():
    result = await undo_book_hotel(sample_input)
    assert result == "hotel123"

@pytest.mark.asyncio
async def test_undo_book_flight():
    result = await undo_book_flight(sample_input)
    assert result == "flight123"
