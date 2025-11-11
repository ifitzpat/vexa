.PHONY: help install test test-unit test-integration test-coverage clean format lint run-example

help:  ## Show this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install all dependencies
	pip install -e .
	pip install -e ".[dev]"
	playwright install chromium
	@echo ""
	@echo "✅ Installation complete!"
	@echo ""
	@echo "System dependencies still needed:"
	@echo "  - GStreamer: sudo apt-get install gstreamer1.0-tools gstreamer1.0-plugins-{base,good,bad,ugly}"
	@echo "  - PipeWire: sudo apt-get install pipewire pipewire-pulse"
	@echo "  - PyGObject: sudo apt-get install python3-gi gir1.2-gst-plugins-bad-1.0"

test:  ## Run all tests
	pytest -v

test-unit:  ## Run only unit tests
	pytest tests/test_bot.py tests/test_signaling.py -v

test-integration:  ## Run integration tests
	pytest tests/test_integration.py -v -m integration

test-coverage:  ## Run tests with coverage report
	pytest --cov=meeting_bridge --cov-report=html --cov-report=term
	@echo ""
	@echo "📊 Coverage report generated in htmlcov/index.html"

test-fast:  ## Run tests excluding slow tests
	pytest -v -m "not slow"

clean:  ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	@echo "✅ Cleaned up generated files"

format:  ## Format code with black
	black meeting_bridge/ tests/ examples/
	@echo "✅ Code formatted"

lint:  ## Run linters
	flake8 meeting_bridge/ tests/
	mypy meeting_bridge/
	@echo "✅ Linting complete"

check:  ## Run format, lint, and tests
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) test

run-server:  ## Run signaling server standalone
	python -m meeting_bridge.signaling

run-example-meet:  ## Run simple receive example (requires MEET_URL env var)
	@if [ -z "$(MEET_URL)" ]; then \
		echo "❌ Please set MEET_URL environment variable"; \
		echo "Example: make run-example-meet MEET_URL=https://meet.google.com/abc-defg-hij"; \
		exit 1; \
	fi
	python examples/simple_receive.py "$(MEET_URL)"

dev-install:  ## Install in development mode
	pip install -e ".[dev]"

pipewire-status:  ## Check PipeWire status
	@echo "PipeWire Status:"
	@systemctl --user status pipewire | head -n 5 || echo "PipeWire not running via systemd"
	@echo ""
	@echo "PipeWire Nodes:"
	@pw-cli list-objects Node | grep -A 3 "meeting" || echo "No meeting nodes found"

pipewire-restart:  ## Restart PipeWire
	systemctl --user restart pipewire
	@echo "✅ PipeWire restarted"

gstreamer-test:  ## Test GStreamer installation
	@echo "Testing GStreamer installation..."
	@gst-inspect-1.0 pipewiresrc > /dev/null && echo "✅ pipewiresrc available" || echo "❌ pipewiresrc not found"
	@gst-inspect-1.0 pipewiresink > /dev/null && echo "✅ pipewiresink available" || echo "❌ pipewiresink not found"
	@gst-inspect-1.0 webrtcbin > /dev/null && echo "✅ webrtcbin available" || echo "❌ webrtcbin not found"
	@gst-inspect-1.0 opusenc > /dev/null && echo "✅ opusenc available" || echo "❌ opusenc not found"
	@gst-inspect-1.0 opusdec > /dev/null && echo "✅ opusdec available" || echo "❌ opusdec not found"

docs:  ## Generate documentation
	@echo "Documentation available in:"
	@echo "  - README.md - Project overview"
	@echo "  - USAGE.md - Complete usage guide"
	@echo "  - examples/gstreamer_pipelines.md - GStreamer examples"

version:  ## Show version info
	@python -c "import meeting_bridge; print(f'Meeting Audio Bridge v{meeting_bridge.__version__}')"
	@python --version
	@playwright --version
	@gst-inspect-1.0 --version | head -n 1

.DEFAULT_GOAL := help
