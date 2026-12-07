import logging
from functools import cache
from services.model_metrics_service import get_all_model_metrics_for_symbol, _filter_available_metrics
from database.db import get_next_close_prediction, get_next_close_date, get_prediction_features

logger = logging.getLogger(__name__)

def _clean_prompt_data(data: dict | None) -> dict:
    if not data:
        return {}

    return {
        key: value
        for key, value in data.items()
        if value is not None
    }

def create_stock_chat_tools(symbol : str, models:dict):
    """ Build one chat turn's read-only tools for the stock selected by the application."""

    symbol = symbol.upper()
    models_for_symbol = models.get(symbol, {})

    
    #tool calling funcs:
    @cache
    def get_prediction_date():
        logger.info("Retrieving prediction date from database for %s.", symbol) #test logging

        prediction_date, _ = get_next_close_date(symbol)

        return prediction_date

    
    def get_stock_chat_metrics():
        """Get historical model accuracy and strategy performance metrics for the selected stock, including RMSE, MAE, hit ratio, Sharpe ratio and total return."""

            
        logger.info("Executing get_stock_chat_metrics tool for %s.", symbol)

        try: 
            #func for calling current existing metrics for all models
            model_evaluation_results = get_all_model_metrics_for_symbol(symbol, models)
            cleaned_all_model_metrics = _filter_available_metrics(model_evaluation_results)

        except Exception:
            logger.exception( "Failed to retrieve model metrics for %s.", symbol,)

            return {"symbol": symbol, "error":"model_metrics_unavailable" }
        
        if not cleaned_all_model_metrics:
            return{"symbol" : symbol, "error" : "model_metrics_unavailable"}

        return{"symbol":symbol, "model_metrics": cleaned_all_model_metrics}



    def get_stock_predictions():
        """Get the next predicted closing price and decimal return for each model of the selected stock."""

        logger.info("Executing get_stock_predictions tool for %s.", symbol)

        predictions = {}

        try:
            prediction_date = get_prediction_date()

            if not prediction_date:
                return {"symbol": symbol, "error": "prediction_date_unavailable"}

            for model_type in models_for_symbol:

                predicted_return, predicted_close = get_next_close_prediction(symbol, prediction_date, model_type)

                if predicted_return is None or predicted_close is None:
                    continue

                predictions[model_type] = {"predicted_return": predicted_return, "predicted_close": predicted_close}

        except Exception:
            logger.exception("Failed to retrieve predictions for %s.", symbol)
            return {"symbol": symbol, "error": "predictions_unavailable"}

        if not predictions:
            return {"symbol": symbol, "error": "predictions_unavailable"}

        return {
            "symbol": symbol,"prediction_date": str(prediction_date),"model_predictions": predictions}
    
    def get_stock_prediction_features() -> dict:
        """Get the input features used for stock predictions, including RSI, volatility, moving averages and other technical indicators."""

        logger.info("Executing get_stock_prediction_features tool for %s.", symbol)

        model_prediction_features = {}

        try:
            prediction_date = get_prediction_date()

            if not prediction_date:
                return {"symbol": symbol, "error": "prediction_date_unavailable"}

            for model_type in models_for_symbol:

                prediction_features = get_prediction_features(symbol, prediction_date, model_type)
                cleaned_features = _clean_prompt_data(prediction_features)

                if cleaned_features:
                    model_prediction_features[model_type] = cleaned_features

        except Exception:
            logger.exception("Failed to retrieve prediction features for %s.", symbol)
            return {"symbol": symbol, "error": "prediction_features_unavailable"}

        if not model_prediction_features:
            return {"symbol": symbol, "error": "prediction_features_unavailable"}

        return {"symbol": symbol, "prediction_date": str(prediction_date),"model_prediction_features": model_prediction_features}

    
    return(get_stock_chat_metrics, get_stock_predictions, get_stock_prediction_features)