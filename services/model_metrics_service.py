from database.db import get_model_metrics
import logging
import math
logger = logging.getLogger(__name__)



def get_all_model_metrics_for_symbol(symbol: str, models: dict):
    models_for_symbol = models.get(symbol, {})

    if not models_for_symbol:
        logger.error("No models for %s. Available tickers: %s", symbol, list(models.keys()))
        return None
    
    model_metrics ={model_type: get_model_metrics(symbol, model_type)
                    for model_type in models_for_symbol}
    
    if not model_metrics:
        logger.error("No model metrics for symbol: %s and model types: %s", symbol, list(models_for_symbol.keys()))
        return None
    
    return model_metrics


#clear None values for AI usage
def _filter_available_metrics(model_evaluation_results: dict | None):
    if not model_evaluation_results:
        logger.error("No model metrics has been sent.")
        return {}
    
    cleaned_model_evaluation_results = {}
    for model_type, current_model_metrics in model_evaluation_results.items():
        if not model_type or not current_model_metrics:
            continue

        cleaned_metrics={}

        for category_name, category_metrics in current_model_metrics.items():
            if not category_name or not category_metrics:
                continue

            cleaned_category_metrics={}

            for metric_name, value in category_metrics.items():

                #if value is not None, not empty or float("nan") etc. :
                if metric_name and isinstance(value, (int, float)) and math.isfinite(value):
                    cleaned_category_metrics [metric_name] = value

            if cleaned_category_metrics:
                cleaned_metrics[category_name] = cleaned_category_metrics

        if cleaned_metrics:
            cleaned_model_evaluation_results[model_type] = cleaned_metrics 

    return cleaned_model_evaluation_results















