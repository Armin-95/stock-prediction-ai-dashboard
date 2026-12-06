import logging
from services.model_metrics_service import get_all_model_metrics_for_symbol, _filter_available_metrics

logger = logging.getLogger(__name__)

def create_stock_chat_tools(symbol : str, models:dict):
    """ Build one chat turn's read-only tools for the stock selected by the application."""

    symbol = symbol.upper()
    
    #tool calling funcs:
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
    
    return(get_stock_chat_metrics,)