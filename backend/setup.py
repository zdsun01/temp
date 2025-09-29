from setuptools import setup, find_packages

setup(
    name="aurora_bid_engine",
    version="0.1.0",
    author="Your Name",
    description="A Reinforcement Learning-Based Real-Time Bidding and Budget Optimization Engine",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=open("requirements.txt").read().splitlines(),
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
        "License :: OSI Approved :: MIT License",
    ],
    entry_points={
        "console_scripts": [
            "aurora-bid=serving.api:main"
        ]
    }
)
