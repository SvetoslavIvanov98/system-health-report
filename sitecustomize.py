"""
Compatibility shim for older packages expecting configparser.SafeConfigParser.

Python 3.13 removed SafeConfigParser; stdeb still references it.
This file is auto-imported by Python at startup if present on sys.path,
so placing it in the project root ensures the alias is available during
setup.py execution without patching third-party packages.
"""

import configparser as _configparser

# Provide SafeConfigParser alias for packages that still import it
if not hasattr(_configparser, "SafeConfigParser"):
    _configparser.SafeConfigParser = _configparser.ConfigParser  # type: ignore[attr-defined]
