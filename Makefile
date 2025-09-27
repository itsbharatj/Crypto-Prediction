## Runs the trades service as a standalone Python app
dev: 
	uv run services/${service}/src/${service}/main.py
# 	uv run -m ${service}.main


push: 
	kind load docker-image ${service}:dev --name rwml-34fa

build: 
	docker build -t ${service}:dev -f docker/${service}.Dockerfile .

deploy: build push
	-kubectl delete -f development/dev/${service}/${service}.yaml --ignore-not-found=true
	kubectl apply -f development/dev/${service}/${service}.yaml


lint: 
	ruff check . --fix