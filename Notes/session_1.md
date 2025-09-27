## Goals for the session (Make a microservice): 

- [x] How to deploy Kafka in our dev kubernetes cluster. 
- [x] Deploy the Kafka UI to our Dev Environment
- [x] Push some fake data to Kafka 
- [x] Push some real data to Kafka


Trick to check the connectivity to the Kafka broker: 

    $ nc -vvv localhost 31234

Using port forwarding on Kafka UI to display them on the browser: 

    $ kubectl -n kafka port-forward svc/kafka-ui 8182:8080

Standard Link for Kafka UI: 

    `127.0.0.1:8182`