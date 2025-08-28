from setuptools import setup, find_packages
import configparser as _configparser  # Python 3.13 compatibility for stdeb

# stdeb still references configparser.SafeConfigParser, which was removed in 3.13
if not hasattr(_configparser, "SafeConfigParser"):
    _configparser.SafeConfigParser = _configparser.ConfigParser  # type: ignore[attr-defined]

setup(
    name="sysreport",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "psutil",
        "reportlab",
        "matplotlib"
    ],
    description="System Health PDF Report Generator",
    long_description=(
        "System Health PDF Report Generator that collects CPU, memory, disk, and process stats and saves a PDF."
    ),
    long_description_content_type="text/markdown",
    entry_points={
        "console_scripts": [
            "sysreport=sysreport.report:main"
        ]
    },
    author="Your Name",
    url="https://github.com/yourusername/sysreport",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: POSIX :: Linux",
    ],
)
