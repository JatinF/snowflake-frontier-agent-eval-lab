.PHONY: test eval

test:
	python -m pytest

eval:
	python -m frontier_lab.evals
