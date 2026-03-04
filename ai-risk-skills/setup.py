from setuptools import find_packages, setup

setup(
    name="ai-risk-skills",
    version="0.1.0",
    description="Production-ready deterministic AI risk evaluation skills",
    python_requires=">=3.11",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    extras_require={"dev": ["pytest>=8.0"]},
    entry_points={"console_scripts": ["risk-scan=ai_risk_skills.cli.risk_scan:main"]},
)
