from setuptools import setup, find_packages

# V0 (AutoGen) 的包本体已移入 finrobot_autogen/,但对外 import 名仍是 `finrobot`
_V0_PKG_DIR = "finrobot_autogen/finrobot"

# Read requirements.txt, ignore comments
try:
    with open("finrobot_autogen/requirements.txt", "r") as f:
        REQUIRES = [line.split("#", 1)[0].strip() for line in f if line.strip()]
except:
    print("'finrobot_autogen/requirements.txt' not found!")
    REQUIRES = list()

setup(
    name="financial-intelligence-system",
    version="1.0.0",
    include_package_data=True,
    author="Suraj Prajapati",
    url="https://github.com/prajapatisuraj0229/financial-intelligence-system",
    license="Apache-2.0",
    packages=(
        ["finrobot"]
        + [f"finrobot.{_p}" for _p in find_packages(where=_V0_PKG_DIR)]
        + find_packages(include=["finrobot_equity", "finrobot_equity.*"])
    ),
    package_dir={"finrobot": _V0_PKG_DIR},
    install_requires=REQUIRES,
    description="Financial Intelligence System: Agentic AI platform for financial research, business analytics, financial statement analysis, and automated reporting (built on FinRobot, Apache 2.0).",
    long_description="Financial Intelligence System — customized extension of the open-source FinRobot framework (Apache 2.0).",
    classifiers=[
        # Trove classifiers
        # Full list: https://pypi.python.org/pypi?%3Aaction=list_classifiers
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: Implementation :: CPython",
        "Programming Language :: Python :: Implementation :: PyPy",
    ],
    keywords="Financial Large Language Models, AI Agents",
    platforms=["any"],
    python_requires=">=3.10, <3.12",
)
