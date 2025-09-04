import json
from typing import List

from pydantic import BaseModel

from loguru import logger
from websocket import create_connection

# from .base import TradesAPI
# from .trade import Trade


## So this is like a object with a specific entries
class Trade(BaseModel): 
    product_id: str 
    price: float 
    quantity: float 
    timestamp: str

    def to_dict(self) -> dict: 
        return self.model_dump()

class KrakenWebsocketAPI: 
    def __init__(self,product_ids:list[str]):
        
        self.product_ids = product_ids
        self.URL = 'wss://ws.kraken.com/v2'

        ## Create a websocket client: _ => underscore methods are internal
        self._ws_client = create_connection(self.URL)

        ## Send initial message: 
        self._subscribe(product_ids)



    def get_trades(self) -> list[Trade]: 
        data: str = self._ws_client.recv()

        if 'heartbeat' in data: 
            logger.info('Hearbeat Received') ## What is logger? These are nice formatted logs: Timestamps, where we got it from
            return [] ## Return empty trades
    

        ## Transform raw strings into a JSON object: 
        try: 
            data = json.loads(data)
        except:
            logger.error(f'Error decoding JSON: {data}')
            return []

        try: 
            trades_data = data['data']
            logger.info(f'Trade Recorded: {trades_data}')
        except: 
            logger.error(f'No `data` field in the message {data}')
            return []
        
        trades = [
            Trade(
                    product_id=trade['symbol'],
                    price=trade['price'], 
                    quantity=trade['qty'], 
                    timestamp=trade['timestamp']
                )
                for trade in trades_data

        ]
        
        return trades



    def _subscribe(self, product_ids:list[str]): 
        '''
            Subscribes to the websocket for the given `product_ids`
            and waits for the initial snapshot
        '''

        self._ws_client.send(
            json.dumps(
                {
                'method':'subscribe', 
                'params': {
                    'channel': 'trade', 
                    'symbol': self.product_ids, 
                    'snapshot': False,
                }
            }
            )
        )

        ## For all the product ids, ignore teh first two messages, as they would be welcome messages.
        for _ in product_ids: 
            for i in range(2): 
                self._ws_client.recv()

        # breakpoint()


# class KrakenWebsocketAPI(TradesAPI):
#     URL = 'wss://ws.kraken.com/v2'

#     def __init__(self, pairs: List[str]):
#         self.pairs = pairs

#         # create a websocket client
#         self._ws_client = create_connection(self.URL)

#         # subscribe to the websocket
#         self._subscribe()

#     def get_trades(self) -> List[Trade]:
#         """
#         Fetches the trades fromm the Kraken Websocket APIs and returns them as a list of Trade objects.

#         Returns:
#             List[Trade]: A list of Trade objects.
#         """
#         # receive the data from the websocket
#         data = self._ws_client.recv()

#         if 'heartbeat' in data:
#             logger.info('Heartbeat received')
#             return []

#         # transform raw string into a JSON object
#         try:
#             data = json.loads(data)
#         except json.JSONDecodeError as e:
#             logger.error(f'Error decoding JSON: {e}')
#             return []

#         try:
#             trades_data = data['data']
#         except KeyError as e:
#             logger.error(f'No `data` field with trades in the message {e}')
#             return []

#         trades = [
#             Trade.from_kraken_websocket_api_response(
#                 pair=trade['symbol'],
#                 price=trade['price'],
#                 volume=trade['qty'],
#                 timestamp=trade['timestamp'],
#             )
#             for trade in trades_data
#         ]
#         # breakpoint()
#         return trades

#     def is_done(self) -> bool:
#         return False

#     def _subscribe(self):
#         """
#         Subscribes to the websocket and waits for the initial snapshot.
#         """
#         # send a subscribe message to the websocket
#         self._ws_client.send(
#             json.dumps(
#                 {
#                     'method': 'subscribe',
#                     'params': {
#                         'channel': 'trade',
#                         'symbol': self.pairs,
#                         'snapshot': False,
#                     },
#                 }
#             )
#         )

#         for _ in self.pairs:
#             _ = self._ws_client.recv()
#             _ = self._ws_client.recv()


# def datestr2milliseconds(iso_time: str) -> int:
#     """
#     Convert ISO format datetime string to Unix milliseconds timestamp.

#     Args:
#         iso_time (str): ISO format datetime string (e.g. '2023-09-25T07:49:37.708706Z')

#     Returns:
#         int: Unix timestamp in milliseconds
#     """
#     from datetime import datetime

#     dt = datetime.strptime(iso_time, '%Y-%m-%dT%H:%M:%S.%fZ')
#     return int(dt.timestamp() * 1000)