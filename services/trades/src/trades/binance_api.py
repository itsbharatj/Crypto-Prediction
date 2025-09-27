import json

from loguru import logger
from pydantic import BaseModel
from websocket import create_connection


class Trade(BaseModel):
    symbol: str
    price: str

    def to_dict(self) -> dict:
        return self.model_dump()

class BinanceAPI:
    def __init__(self):
        # self.product_ids = product_ids
        self.URL = 'wss://stream.binance.com:9443/ws'

        ## Creating a web-socket client:
        self._ws_client = create_connection(self.URL)

        self._subscribe()

    def get_price(self):
        data  = self._ws_client.recv()

        try:
            data = json.loads(data)
            trades_data = [
                Trade(
                    symbol=data['s'],
                    price=data['p']
                )
            ]
            logger.info("Recorded Message")

        except Exception:
            logger.error('Error Decoding Message')
            return []

        return trades_data

    def _subscribe(self):
        '''
            Subscribes to the websocket for the given `product_ids`
            and waits for the initial snapshot
        '''

        self._ws_client.send(
            json.dumps(
                {
                'method':'SUBSCRIBE',
                'params': [
                    # "!markPrice@arr"
                    "btcusdt@aggTrade"
                    # "BTCUSDT@markPrice@1s"
                ],
                "id": 1
            }
            )
        )

        ## For all the product ids, ignore teh first two messages, as they would be welcome messages.

        self._ws_client.recv()




def main():
    ## Testing the API:

    api = BinanceAPI()
    for _ in range(100):
        api.get_price()

if __name__ == "__main__":
    main()
