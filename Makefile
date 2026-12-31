.PHONY: test demo images samples
test:
	python -m unittest discover -s tests -t .
demo:
	python examples/partition_demo.py
samples:
	python scripts/make_samples.py
images:
	python scripts/make_images.py
