from datetime import date
from unittest.mock import Mock, patch

import pytest

from services import stock_chat_service as service
from services import stock_chat_tools as tools
from services.ai import stock_chat_ai as ai

MODELS = {"AAPL": {"ridge": None}}
DAY = date(2026, 12, 7)

@pytest.fixture
def lookup_date():
    with patch.object(tools,"get_next_close_date",return_value=(DAY, None)) as lookup: 
        yield lookup


def test_predictions_keep_zero_return(lookup_date):

    #arrange
    _, predict, _ = tools.create_stock_chat_tools("aapl", MODELS)

    lookup_date.assert_not_called()

    with patch.object(tools, "get_next_close_prediction", return_value=(0.0, 200.0)) as mock_read_prediction:

        # Act
        result = predict()

    #Assert
    lookup_date.assert_called_once_with("AAPL")
    mock_read_prediction.assert_called_once_with("AAPL", DAY, "ridge")

    assert result["model_predictions"]["ridge"] == {
        "predicted_return": 0.0,
        "predicted_close": 200.0
    }


def test_chat_rejects_unfinished_tool_call():

    # Arrange
    available_tools = tools.create_stock_chat_tools("AAPL", MODELS)

    mock_client = Mock()

    mock_client.models.generate_content.return_value = Mock(
        function_calls=[{"name": "get_stock_predictions"}],
        text="Let me check the prediction."
    )

    # Act and Assert
    with patch.object(ai, "get_gemini_client", return_value=mock_client):

        with pytest.raises(RuntimeError, match="AI did not finish the stock lookup"):

            ai.ask_stock_chat(
                "AAPL",
                "What is the predicted close?",
                available_tools
            )

    config = mock_client.models.generate_content.call_args.kwargs["config"]

    assert config.tools == list(available_tools)
