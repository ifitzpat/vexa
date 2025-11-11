# Spin-Off Guide: Setting Up meeting-audio-bridge in a New Repository

This guide will walk you through setting up `meeting-audio-bridge` as a standalone project in its own Git repository.

## Overview

The `meeting-audio-bridge` project is currently located at `/home/user/meeting-audio-bridge/` and is completely independent from the Vexa project. This guide will help you move it to its own repository.

## Project Structure

```
meeting-audio-bridge/
├── .gitignore                      # Git ignore patterns
├── README.md                       # Project overview
├── USAGE.md                        # Complete usage guide
├── IMPLEMENTATION_SUMMARY.md       # Implementation details
├── setup.py                        # Package setup
├── requirements.txt                # Python dependencies
├── pytest.ini                      # Pytest configuration
├── Makefile                        # Development commands
│
├── meeting_bridge/                 # Main package
│   ├── __init__.py                # Package exports
│   ├── bot.py                     # MeetingBot implementation
│   ├── signaling.py               # SignalingServer implementation
│   └── browser_bridge.js          # Browser-side JavaScript
│
├── tests/                          # Test suite
│   ├── __init__.py                # Tests package init
│   ├── conftest.py                # Pytest fixtures
│   ├── test_bot.py                # Bot unit tests
│   ├── test_signaling.py          # Signaling tests
│   └── test_integration.py        # Integration tests
│
└── examples/                       # Usage examples
    ├── simple_receive.py           # Basic example
    ├── bidirectional.py            # Two-way audio example
    └── gstreamer_pipelines.md      # Pipeline cookbook
```

## Step-by-Step Setup

### Step 1: Create New Repository

Choose one of these options:

#### Option A: GitHub

```bash
# On GitHub, create a new repository named "meeting-audio-bridge"
# Then clone it locally:
git clone git@github.com:YOUR_USERNAME/meeting-audio-bridge.git
cd meeting-audio-bridge
```

#### Option B: GitLab

```bash
# On GitLab, create a new project named "meeting-audio-bridge"
# Then clone it locally:
git clone git@gitlab.com:YOUR_USERNAME/meeting-audio-bridge.git
cd meeting-audio-bridge
```

#### Option C: Self-hosted Git

```bash
mkdir meeting-audio-bridge
cd meeting-audio-bridge
git init
git remote add origin YOUR_GIT_URL
```

### Step 2: Copy Project Files

Copy all files from the current location:

```bash
# From the parent directory
cp -r /home/user/meeting-audio-bridge/* /path/to/your/new/repo/meeting-audio-bridge/

# Or if you're already in the new repo directory:
cd /path/to/your/new/repo/meeting-audio-bridge
cp -r /home/user/meeting-audio-bridge/* .
```

**Files to copy (complete list):**

```
.gitignore
README.md
USAGE.md
IMPLEMENTATION_SUMMARY.md
setup.py
requirements.txt
pytest.ini
Makefile
meeting_bridge/__init__.py
meeting_bridge/bot.py
meeting_bridge/signaling.py
meeting_bridge/browser_bridge.js
tests/__init__.py
tests/conftest.py
tests/test_bot.py
tests/test_signaling.py
tests/test_integration.py
examples/simple_receive.py
examples/bidirectional.py
examples/gstreamer_pipelines.md
```

### Step 3: Customize for Your Repository

#### 3.1 Update README.md

Edit `README.md` and update:

```markdown
# Update repository URL
- 🌐 [Repository](https://github.com/YOUR_USERNAME/meeting-audio-bridge)

# Update installation instructions if needed
```bash
git clone https://github.com/YOUR_USERNAME/meeting-audio-bridge.git
cd meeting-audio-bridge
pip install -e .
```
```

#### 3.2 Update setup.py

Edit `setup.py` and customize:

```python
setup(
    name="meeting-audio-bridge",
    version="0.1.0",
    description="Two-way audio access for Teams and Google Meet",
    author="YOUR_NAME",              # ← Update this
    author_email="you@example.com",  # ← Update this
    url="https://github.com/YOUR_USERNAME/meeting-audio-bridge",  # ← Update this
    # ... rest of the config
)
```

#### 3.3 Add LICENSE (Optional)

Choose a license and create `LICENSE` file:

```bash
# Example: MIT License
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2024 YOUR_NAME

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF
```

### Step 4: Initial Git Commit

```bash
# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: meeting-audio-bridge

Two-way audio access for Teams and Google Meet using:
- Python + Playwright for meeting automation
- GStreamer webrtcbin for audio processing
- PipeWire for audio routing

Features:
- Google Meet support
- Microsoft Teams support
- Bidirectional audio
- TDD with 70+ tests
- Comprehensive examples"

# Push to remote
git push -u origin main
# or: git push -u origin master
```

### Step 5: Set Up Development Environment

#### 5.1 System Dependencies

Install required system packages:

**Ubuntu/Debian:**
```bash
# GStreamer
sudo apt-get update
sudo apt-get install -y \
    gstreamer1.0-tools \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly \
    gstreamer1.0-libav \
    python3-gi \
    gir1.2-gst-plugins-bad-1.0

# PipeWire
sudo apt-get install -y \
    pipewire \
    pipewire-pulse \
    pipewire-audio-client-libraries

# Other dependencies
sudo apt-get install -y \
    python3-dev \
    python3-pip \
    python3-venv
```

**Fedora/RHEL:**
```bash
sudo dnf install -y \
    gstreamer1-plugins-{base,good,bad-free,ugly-free} \
    gstreamer1-libav \
    python3-gobject \
    pipewire \
    pipewire-pulseaudio \
    python3-devel
```

**Arch Linux:**
```bash
sudo pacman -S \
    gstreamer \
    gst-plugins-{base,good,bad,ugly} \
    gst-libav \
    python-gobject \
    pipewire \
    pipewire-pulse
```

#### 5.2 Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

#### 5.3 Install Python Dependencies

```bash
# Install in development mode
make install

# Or manually:
pip install -e .
pip install -e ".[dev]"
playwright install chromium
```

### Step 6: Verify Installation

```bash
# Check that everything is installed correctly
make version

# Expected output:
# Meeting Audio Bridge v0.1.0
# Python 3.x.x
# Playwright 1.x.x
# GStreamer 1.x.x

# Test GStreamer components
make gstreamer-test

# Check PipeWire status
make pipewire-status
```

### Step 7: Run Tests

```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run only fast tests
make test-fast
```

**Expected output:**
```
============================= test session starts ==============================
collected 70+ items

tests/test_bot.py::TestMeetingBotInit::test_create_bot_with_google_meet_url PASSED
tests/test_bot.py::TestMeetingBotInit::test_create_bot_with_teams_url PASSED
...
============================== 70+ passed in X.XXs ===============================
```

### Step 8: Try Examples

```bash
# Simple receive example
python examples/simple_receive.py "https://meet.google.com/YOUR-MEETING-CODE"

# Bidirectional example
python examples/bidirectional.py "https://teams.microsoft.com/YOUR-MEETING-URL"
```

## Configuration and Customization

### Environment Variables

You can configure the project using environment variables:

```bash
# Custom signaling server port
export SIGNALING_PORT=8080

# Custom bot name
export BOT_NAME="MyCustomBot"

# Headless mode
export HEADLESS=true
```

### Custom GStreamer Pipeline

To use a custom GStreamer pipeline:

```python
from meeting_bridge.signaling import SignalingServer, GStreamerPipeline

# Define your custom pipeline
custom_pipeline = """
webrtcbin name=sendrecv
! queue
! rtpopusdepay
! opusdec
! audioconvert
! YOUR CUSTOM PROCESSING HERE
! pipewiresink stream-properties="props,node.name=meeting-to-app"
"""

pipeline = GStreamerPipeline(pipeline_string=custom_pipeline)
server = SignalingServer(pipeline=pipeline)
```

## Continuous Integration (CI/CD)

### GitHub Actions

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install system dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y \
          gstreamer1.0-tools \
          gstreamer1.0-plugins-base \
          gstreamer1.0-plugins-good \
          python3-gi \
          gir1.2-gst-plugins-bad-1.0

    - name: Install Python dependencies
      run: |
        pip install -e ".[dev]"
        playwright install chromium

    - name: Run tests
      run: make test

    - name: Run coverage
      run: make test-coverage

    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

### GitLab CI

Create `.gitlab-ci.yml`:

```yaml
image: python:3.11

stages:
  - test

before_script:
  - apt-get update
  - apt-get install -y gstreamer1.0-tools gstreamer1.0-plugins-base python3-gi
  - pip install -e ".[dev]"
  - playwright install chromium --with-deps

test:
  stage: test
  script:
    - make test
    - make test-coverage
  coverage: '/TOTAL.*\s+(\d+%)$/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: coverage.xml
```

## Publishing to PyPI (Optional)

If you want to publish your package to PyPI:

### 1. Update setup.py

Ensure all metadata is correct:

```python
setup(
    name="meeting-audio-bridge",
    version="0.1.0",  # Update for each release
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Communications :: Telephony",
        "Topic :: Multimedia :: Sound/Audio",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
```

### 2. Build and Upload

```bash
# Install build tools
pip install build twine

# Build distribution
python -m build

# Upload to Test PyPI (optional)
twine upload --repository testpypi dist/*

# Upload to PyPI
twine upload dist/*
```

### 3. Install from PyPI

```bash
pip install meeting-audio-bridge
```

## Docker Support (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gstreamer1.0-tools \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly \
    gstreamer1.0-libav \
    python3-gi \
    gir1.2-gst-plugins-bad-1.0 \
    pipewire \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium --with-deps

# Copy application
COPY . .
RUN pip install -e .

# Expose signaling server port
EXPOSE 9001

# Run application
CMD ["python", "examples/simple_receive.py"]
```

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  meeting-bridge:
    build: .
    environment:
      - MEETING_URL=${MEETING_URL}
      - BOT_NAME=${BOT_NAME:-AudioBot}
    volumes:
      - /run/user/1000/pipewire-0:/run/user/1000/pipewire-0
    network_mode: host
```

Usage:

```bash
# Build
docker-compose build

# Run
MEETING_URL="https://meet.google.com/abc-defg-hij" docker-compose up
```

## Branching Strategy

Recommended Git workflow:

```bash
# Main branches
main (or master) - stable releases
develop - development branch

# Feature branches
git checkout -b feature/new-feature develop
git commit -m "Add new feature"
git push origin feature/new-feature
# Create PR to develop

# Release branches
git checkout -b release/0.2.0 develop
# Update version numbers
git commit -m "Bump version to 0.2.0"
git checkout main
git merge release/0.2.0
git tag -a v0.2.0 -m "Version 0.2.0"
git push origin main --tags
```

## Documentation Hosting

### GitHub Pages

Create `.github/workflows/docs.yml`:

```yaml
name: Deploy Docs

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./docs
```

Then enable GitHub Pages in your repository settings.

### ReadTheDocs

1. Sign up at https://readthedocs.org/
2. Import your GitHub repository
3. Create `docs/conf.py` and `docs/index.rst`
4. Documentation will auto-build on each commit

## Troubleshooting

### Issue: Tests fail with "gi.repository not found"

```bash
# Install PyGObject system dependencies
sudo apt-get install python3-gi python3-gi-cairo gir1.2-gtk-3.0
pip install PyGObject
```

### Issue: Playwright browser not found

```bash
playwright install chromium
# Or with system dependencies:
playwright install chromium --with-deps
```

### Issue: PipeWire not running

```bash
# Start PipeWire
systemctl --user start pipewire

# Enable on boot
systemctl --user enable pipewire
```

### Issue: Permission denied for audio

```bash
# Add user to audio group
sudo usermod -aG audio $USER

# Reboot or re-login
```

## Maintenance Checklist

Regular maintenance tasks:

- [ ] Update dependencies: `pip install --upgrade -r requirements.txt`
- [ ] Run security audit: `pip install safety && safety check`
- [ ] Update Playwright: `playwright install chromium`
- [ ] Run all tests: `make test`
- [ ] Check for deprecation warnings
- [ ] Update documentation
- [ ] Review and close stale issues
- [ ] Tag releases

## Support and Community

Consider setting up:

- **Issue templates** (`.github/ISSUE_TEMPLATE/`)
- **Pull request template** (`.github/PULL_REQUEST_TEMPLATE.md`)
- **Contributing guide** (`CONTRIBUTING.md`)
- **Code of conduct** (`CODE_OF_CONDUCT.md`)
- **Discussion forum** (GitHub Discussions, Discord, etc.)

## Next Steps

1. ✅ Copy all files to new repository
2. ✅ Update metadata (author, URLs)
3. ✅ Make initial commit
4. ✅ Install dependencies
5. ✅ Run tests to verify
6. ✅ Try examples
7. ✅ Set up CI/CD (optional)
8. ✅ Add documentation hosting (optional)
9. ✅ Publish to PyPI (optional)
10. ✅ Share with community!

## Quick Reference Commands

```bash
# Development
make help              # Show all available commands
make install           # Install dependencies
make test              # Run all tests
make test-coverage     # Run tests with coverage
make format            # Format code with black
make lint              # Run linters
make clean             # Clean generated files

# Running
python examples/simple_receive.py "MEETING_URL"
python examples/bidirectional.py "MEETING_URL"
python -m meeting_bridge.signaling  # Run server standalone

# Testing
pytest -v                           # Verbose tests
pytest tests/test_bot.py -v         # Specific test file
pytest -m "not slow"                # Skip slow tests
pytest --cov-report=html            # Coverage report

# Git
git status
git add .
git commit -m "Your message"
git push origin main
git tag -a v0.1.0 -m "Release 0.1.0"
git push --tags
```

## Summary

Your `meeting-audio-bridge` project is now ready to be a standalone repository! All files are self-contained with no dependencies on the original Vexa project. The TDD approach ensures you have a solid test foundation, and the comprehensive documentation makes it easy for others (and future you) to use and maintain.

Happy coding! 🚀
