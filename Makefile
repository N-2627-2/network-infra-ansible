SHELL := /bin/bash
GNS3_SERVER ?= $(shell curl -sf http://127.0.0.1:80/v2/version >/dev/null 2>&1 && echo http://127.0.0.1:80 || echo http://127.0.0.1:3080)
COMPUTE_ID  ?= local

.PHONY: all setup topology configure verify quarantine-demo release-demo

all: setup topology configure verify

setup:
	GNS3_SERVER=$(GNS3_SERVER) COMPUTE_ID=$(COMPUTE_ID) ./scripts/setup_env.sh

topology:
	python3 scripts/build_topology.py --server $(GNS3_SERVER) --compute $(COMPUTE_ID) --recreate

configure:
	cd ansible && ansible-playbook -i inventory/hosts.yml playbooks/site.yml

verify:
	cd ansible && GNS3_SERVER=$(GNS3_SERVER) ansible-playbook -i inventory/hosts.yml playbooks/verify.yml

quarantine-demo:
	cd ansible && ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
		-e "target_ip=10.20.30.45 mode=acl action=isolate audit_id=DEMO-001"

release-demo:
	cd ansible && ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
		-e "target_ip=10.20.30.45 mode=acl action=release audit_id=DEMO-001"
