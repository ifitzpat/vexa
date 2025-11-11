from setuptools import setup, find_packages

setup(
    name="meeting-audio-bridge",
    version="0.1.0",
    description="Two-way audio access for Teams and Google Meet",
    author="",
    author_email="",
    packages=find_packages(),
    package_data={
        'meeting_bridge': ['*.js'],
    },
    install_requires=[
        "playwright>=1.40.0",
        "aiohttp>=3.9.0",
        "PyGObject>=3.46.0",
    ],
    extras_require={
        'dev': [
            'pytest>=7.4.0',
            'pytest-asyncio>=0.21.0',
            'pytest-cov>=4.1.0',
            'pytest-mock>=3.12.0',
            'black>=23.0.0',
            'flake8>=6.1.0',
            'mypy>=1.7.0',
        ]
    },
    python_requires='>=3.8',
)
