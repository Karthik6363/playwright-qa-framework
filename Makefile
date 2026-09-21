.PHONY: install test test-headed report clean serve

install:
	pip install -r requirements.txt
	playwright install --with-deps chromium

test:                      ## run the suite
	pytest --alluredir=allure-results

test-headed:               ## watch it run in a real browser
	HEADLESS=0 pytest

report:                    ## open the Allure report
	allure serve allure-results

serve:                     ## run the demo app on its own
	python demo_app/server.py --port 8100

clean:
	rm -rf allure-results allure-report .pytest_cache
	find . -name __pycache__ -type d -exec rm -rf {} +
