from quixstreams import Application 
from loguru import logger
from datetime import timedelta
from candles.config import config


def init_candle(trade:dict) -> dict: 
    '''
    Initialize a candle with the first trade
    Returns the initial candle state
    '''

    return {
        'open': trade['price'],
        'high': trade['price'],
        'low': trade['price'],
        'close': trade['price'],
        'volume': trade['quantity'],
        'pair':trade['product_id']
    }

def update_candle(candle:dict, trade:dict) -> dict: 
    '''
    Takes the current candle (aka state) and the new trade, and update the candle state

    Args: 
        candle(dict): The current candle state
        trade(dict): The new trade
    
    Returns: 
        dict: The updated candle store
    
    '''

    candle['high'] = max(candle['high'], trade['price'])
    candle['low'] = min(candle['low'], trade['price'])
    candle['close'] = trade['price']
    candle['volume'] += trade['quantity']

    return candle
def run(
    kafka_broker_address:str,
    kafka_input_topic:str,
    kafka_output_topic:str,
    candle_sec: int, 
    emit_incomplete_candle:bool = False
): 

    '''
        Transforms a stram of input trades inti a stream of output candles

        In 3 Steps: 
        - Ingests trade from the `kafka_input_topic`
        - Aggregates trades into candles 
        - Produces candles to the `kafka_output_topic`


        Args: 
            broker add
            input_topic
            output_topic
        
        Returns: 
            None

    '''

    app = Application( 
        broker_address=kafka_broker_address
    ) 

    ## input topic: 
    input_topic = app.topic(kafka_input_topic, value_deserializer="json")
    output_topic = app.topic(kafka_output_topic, value_serializer="json")

    ## This is a streaming dataframe, connected to a kafka datastream
    sdf = app.dataframe(topic=input_topic)

    #sdf = sdf.update(lambda message: logger.info(f"Input: {message}"))

    sdf = (
        ## Define a tumbling window of 10 minutes
        sdf.tumbling_window(timedelta(seconds=candle_sec)) 

        # Create a "reduce" aggregation with "reducer" and "initilizer" function 
        .reduce(reducer=update_candle, initializer=init_candle)
    )

    if emit_incomplete_candle: 
        ## Emit all the intermediate candles to make the systems more responsive
        sdf = sdf.current()
    else: 
        # Emit only the final candle
        sdf = sdf.final()
    ## Produces the output to the kafka output topic 

        # Extract open, high, low, close, volume, timestamp_ms, pair from the dataframe
    sdf['open'] = sdf['value']['open']
    sdf['high'] = sdf['value']['high']
    sdf['low'] = sdf['value']['low']
    sdf['close'] = sdf['value']['close']
    sdf['volume'] = sdf['value']['volume']
    # sdf['timestamp_ms'] = sdf['value']['timestamp_ms']
    sdf['pair'] = sdf['value']['pair']

    # Extract window start and end timestamps
    sdf['window_start_ms'] = sdf['start']
    sdf['window_end_ms'] = sdf['end']

    # keep only the relevant columns
    sdf = sdf[
        [
            'pair',
            # 'timestamp_ms',
            'open',
            'high',
            'low',
            'close',
            'volume',
            'window_start_ms',
            'window_end_ms',
        ]
    ]

    sdf['candle_seconds'] = candle_sec

    # logging on the console
    sdf = sdf.update(lambda value: logger.debug(f'Candle: {value}'))

    # Step 3. Produce the candles to the output kafka topic
    sdf = sdf.to_topic(output_topic)
    
    ## Clear invalid state store if needed
    app.clear_state()

    ## Start the streaming app
    app.run()

if __name__ == "__main__": 
    run(
        kafka_broker_address = config.kafka_broker_address,
        kafka_input_topic=config.kafka_input_topic,
        kafka_output_topic = config.kafka_output_topic,
        candle_sec = config.candle_sec
    )

