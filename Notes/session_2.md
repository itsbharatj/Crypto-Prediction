## Goals: 

- [x] Build a docker image for our `trades` service. 
- [ ] Deploy this image to our dev Kubernetes Cluster.
    - [ ] Push the image to the docker registry 
    - [ ] Write a deployment.yaml file -> Kubernetes file 
    - [ ] Trigger the deployment with `kubectl apply -f ... ` (manual deployment to start with)
    - [ ] Automatic code linting and formating with ruff and pre-commit
        - [x] Install ruff using uv - `uv tool install ruff@latest`
        - [ ]