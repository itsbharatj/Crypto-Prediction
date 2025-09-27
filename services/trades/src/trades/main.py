# Create an Application instance with Kafka configs
import time

from quixstreams import Application

from trades.config import config  # use 'config' object exported by config.py
from trades.kraken_api import KrakenWebsocketAPI, Trade


def run(kafka_broker_address:str,kafka_topic_name:str, kraken_api = KrakenWebsocketAPI):
    app = Application(
        broker_address=kafka_broker_address,
    )

    # Define a topic "my_topic" with JSON serialization
    # topic = app.topic(name=kafka_topic_name, value_serializer='json') ## If the topic does not exists, it  creates them
    topic = app.topic(name=kafka_topic_name)

    # Create a Producer instance
    with app.get_producer() as producer:

        i = 0

        while True:
            ## 1. Fetch the data
            # event = {"id": "1", "text": f"Hello World! {i}"} ## Don't wanna hardcode an event
            events: list[Trade] = kraken_api.get_trades()

            for event in events:

                # 2. Serialize an event using the defined Topic? Why do we need to serialize this shit?
                message = topic.serialize(key=event.product_id, 
                                          value=event.to_dict())

                # 3. Produce a message into the Kafka topic
                producer.produce(
                    topic=topic.name, value=message.value,key=message.key
                )

            # 4.
            time.sleep(1)

            i+=1

if __name__ == "__main__":
    api = KrakenWebsocketAPI(config.product_id)
    run(
        kafka_broker_address=config.kafka_broker_address,
        kafka_topic_name=config.kafka_topic_name,
        kraken_api=api
    )
