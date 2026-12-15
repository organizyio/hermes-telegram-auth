.PHONY: check test

check:
	python3 scripts/check_repository.py

test: check
