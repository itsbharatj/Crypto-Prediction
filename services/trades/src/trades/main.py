# Create an Application instance with Kafka configs
from quixstreams import Application
import time
from kraken_api import KrakenWebsocketAPI, Trade


def run(kafka_broker_address:str,kafka_topic_name:str, kraken_api = KrakenWebsocketAPI): 
    app = Application(
        broker_address=kafka_broker_address,
    )

    # Define a topic "my_topic" with JSON serialization
    topic = app.topic(name=kafka_topic_name, value_serializer='json') ## If the topic does not exists, it  creates them



    # Create a Producer instance
    with app.get_producer() as producer:

        i = 0

        while True: 
            ## 1. Fetch the data 
            # event = {"id": "1", "text": f"Hello World! {i}"} ## Don't wanna hardcode an event
            events: list[Trade] = kraken_api.get_trades()
    
            for event in events: 

                # 2. Serialize an event using the defined Topic? Why do we need to serialize this shit? 
                message = topic.serialize(value=event.to_dict())

                # 3. Produce a message into the Kafka topic
                producer.produce(
                    topic=topic.name, value=message.value
                )

            # 4. 
            time.sleep(1)

            i+=1 

if __name__ == "__main__": 
    api = KrakenWebsocketAPI(product_ids=['BTC/USD'])

    run(
        kafka_broker_address='localhost:31234',
        kafka_topic_name='trades',
        kraken_api=api
    )