.PHONY: check test lint setup verify-environment

check:
	python3 scripts/check_repository.py
	SPECIFY_FEATURE_DIRECTORY=specs/001-telegram-subscription-auth .specify/scripts/bash/check-prerequisites.sh --json --require-tasks --include-tasks
	python3 -m unittest discover -s tests -v

test: check

lint:
	./scripts/precommit.sh run --all-files

setup:
	./scripts/bootstrap.sh

verify-environment:
	./scripts/verify-environment.sh --full
