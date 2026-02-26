# Gigra Portal - Build & Deploy

# Configuration
IMAGE ?= ghcr.io/xetys/gigra/portal
IMAGE_TAG ?= latest
NAMESPACE ?= gigra
HELM_RELEASE ?= portal
PLATFORM ?= linux/amd64

# Full image reference with tag
IMAGE_FULL := $(IMAGE):$(IMAGE_TAG)

.PHONY: help build generate serve docker-build docker-push docker-run k8s-deploy k8s-delete helm-install helm-upgrade helm-uninstall clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ============================================
# Development
# ============================================

generate: ## Generate index.html from template
	python3 build.py

serve: ## Start local dev server on port 9000
	python3 -m http.server 9000

dev: generate serve ## Generate and serve

# ============================================
# Docker
# ============================================

docker-build: ## Build Docker image
	docker build --platform $(PLATFORM) -t $(IMAGE_FULL) .

docker-push: docker-build ## Build and push Docker image to registry
	docker push $(IMAGE_FULL)

docker-run: docker-build ## Run Docker container locally
	docker run --rm -p 8080:80 $(IMAGE_FULL)

# ============================================
# Kubernetes (raw manifests)
# ============================================

k8s-deploy: ## Deploy to Kubernetes using raw manifests
	kubectl apply -f deploy/k8s/ -n $(NAMESPACE)

k8s-delete: ## Delete from Kubernetes
	kubectl delete -f deploy/k8s/ -n $(NAMESPACE)

k8s-status: ## Show deployment status
	kubectl get pods,svc,ingress -n $(NAMESPACE) -l app=gigra-portal

# ============================================
# Helm
# ============================================

helm-install: ## Install Helm chart
	helm install $(HELM_RELEASE) deploy/helm/portal -n $(NAMESPACE) --create-namespace

helm-upgrade: ## Upgrade Helm release
	helm upgrade $(HELM_RELEASE) deploy/helm/portal -n $(NAMESPACE)

helm-uninstall: ## Uninstall Helm release
	helm uninstall $(HELM_RELEASE) -n $(NAMESPACE)

helm-template: ## Render Helm templates locally
	helm template $(HELM_RELEASE) deploy/helm/portal

helm-lint: ## Lint Helm chart
	helm lint deploy/helm/portal

# ============================================
# CI/CD helpers
# ============================================

ci-build: generate docker-push ## Full CI build (generate + build + push)

# ============================================
# Cleanup
# ============================================

clean: ## Clean generated files
	rm -f index.html
