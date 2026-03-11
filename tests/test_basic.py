"""Basic tests for the package."""

import blenderhelper


def test_version():
    """Test that version is defined."""
    assert hasattr(blenderhelper, "__version__")
    assert isinstance(blenderhelper.__version__, str)


def test_import():
    """Test that the package can be imported."""
    assert blenderhelper is not None
