from setuptools import find_packages, setup

setup(
    name="ai-risk-skills",
    version="0.1.0",
    description="Deterministic AI risk skills including prompt injection detection",
    python_requires=">=3.11",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    extras_require={"dev": ["pytest>=8.0"]},
)
