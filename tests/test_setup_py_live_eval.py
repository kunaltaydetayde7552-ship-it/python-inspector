# -*- coding: utf-8 -*-
#
# This file is part of Requirements-Builder
# Copyright (C) 2015 CERN.
#
# Requirements-Builder is free software; you can redistribute it and/or
# modify it under the terms of the Revised BSD License; see LICENSE
# file for more details.
#
"""Tests for `requirements-builder` module."""

from os.path import abspath
from os.path import dirname
from os.path import join
from pathlib import Path

import pytest

from python_inspector.setup_py_live_eval import iter_requirements

REQ = abspath(join(dirname(__file__), "./data/requirements.devel.txt"))


@pytest.mark.parametrize(
    "setup_py",
    [
        abspath(join(dirname(__file__), "./data/setup.txt")),
        abspath(join(dirname(__file__), "./data/setup-qualifiedfct.txt")),
    ],
)
def test_iter_requirements_with_setup_py(setup_py):
    """Test requirements-builder."""
    # Min
    assert list(iter_requirements("min", [], setup_py)) == ["click==6.1.0", "mock==1.3.0"]

    # PyPI
    assert list(iter_requirements("pypi", [], setup_py)) == ["click>=6.1.0", "mock>=1.3.0"]

    # Dev
    assert list(iter_requirements("dev", [], setup_py)) == ["click>=6.1.0", "mock>=1.3.0"]


@pytest.mark.parametrize(
    "setup_py",
    [
        abspath(join(dirname(__file__), "./data/setup-distutils.txt")),
        abspath(join(dirname(__file__), "./data/setup-distutils-qualifiedfct.txt")),
        abspath(join(dirname(__file__), "./data/setup-distutils-asnames.txt")),
    ],
)
def test_iter_requirements_with_setup_py_noreqs(setup_py):
    """Test against setup.py files which import setup in different ways"""
    # Min
    assert list(iter_requirements("min", [], setup_py)) == []

    # PyPI
    assert list(iter_requirements("pypi", [], setup_py)) == []

    # Dev
    assert list(iter_requirements("dev", [], setup_py)) == []


def test_iter_requirements_supports_removed_safe_config_parser(tmp_path):
    """Legacy setup.py files can still use SafeConfigParser on Python 3.12+."""
    setup_py = tmp_path / "setup.py"
    setup_py.write_text(
        "import configparser\n"
        "from setuptools import setup\n"
        "configparser.SafeConfigParser()\n"
        "setup(name='legacy-safe-configparser', version='1.0', install_requires=[])\n"
    )

    assert list(iter_requirements("pypi", [], str(setup_py))) == []


def test_insecure_setup_fixture_has_non_empty_testpkh_package():
    """The setup.py fixture's imported package must not be a zero-byte file."""
    init_py = Path(__file__).parent / "data" / "insecure-setup-2" / "testpkh" / "__init__.py"

    assert init_py.stat().st_size > 0
    assert "__version__" in init_py.read_text()
