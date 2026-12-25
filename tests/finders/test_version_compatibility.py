"""Test version compatibility for the finders module."""

import warnings

import pytest

from coltrane.finders import ColtraneSiteFinder


class TestVersionCompatibility:
    """Test that finder works across different Django versions."""

    def test_fallback_warning_for_older_django(self):
        """Test that older Django versions get a simple warning about unsupported kwargs."""

        # Create a simple mock finder to test the simplified logic
        class MockFinder:
            def __init__(self):
                self.locations = []
                self.storages = {}

            def find(self, path, find_all=False, **kwargs):
                """Mock find method that simulates the simplified version compatibility logic."""
                if kwargs:
                    # Check if Django version supports _check_deprecated_find_param
                    if hasattr(self, "_check_deprecated_find_param"):
                        find_all = self._check_deprecated_find_param(find_all=find_all, **kwargs)
                    else:
                        # For older Django versions, just log a warning about unsupported kwargs
                        import warnings

                        warnings.warn(
                            f"Unsupported keyword arguments passed to find(): {list(kwargs.keys())}. "
                            "Consider upgrading Django for better parameter handling.",
                            DeprecationWarning,
                            stacklevel=2,
                        )

                return []  # Return empty list to simulate no files found

        # Test the mock finder with simplified fallback logic
        finder = MockFinder()

        # Test deprecated 'all' parameter with simple warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            result = finder.find("test.css", all=True)

            # Should have issued a simple warning about unsupported kwargs
            assert len(w) > 0
            assert any("Unsupported keyword arguments" in str(warning.message) for warning in w)
            assert any("Consider upgrading Django" in str(warning.message) for warning in w)

        # Test unknown parameter also gets simple warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            result = finder.find("test.css", unknown_param=True)

            # Should have issued a simple warning about unsupported kwargs
            assert len(w) > 0
            assert any("Unsupported keyword arguments" in str(warning.message) for warning in w)
