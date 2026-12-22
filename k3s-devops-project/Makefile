.PHONY: install deploy verify backup
install:
	./scripts/install-k3s.sh
deploy:
	./scripts/deploy.sh
verify:
	./scripts/verify.sh
backup:
	kubectl apply -f database/backup-now.yaml
