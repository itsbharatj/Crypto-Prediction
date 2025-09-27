#!/bin/bash
mise kubectl create namespace kafka 
mise kubectl create -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka
mise kubectl apply -f manifests/kafka-e11b.yaml

