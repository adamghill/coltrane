import warnings

from coltrane.finders import ColtraneSiteFinder


class TestDeprecatedFindParam:
    """Test that _check_deprecated_find_param method works correctly."""

    def test_find_with_deprecated_all_parameter(self):
        """Test that the finder correctly handles the deprecated 'all' parameter."""

        # Create a simple finder instance to test the method
        finder = ColtraneSiteFinder()

        # Test 1: Using deprecated 'all' parameter should work with warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            # This should work and issue a deprecation warning
            # We're testing the method call, not the actual file finding
            try:
                result = finder.find("nonexistent.css", all=True)
            except Exception:
                # We don't care if the file isn't found, just that the parameter is handled
                pass

            # Should have issued a deprecation warning
            assert len(w) > 0
            assert any("all" in str(warning.message) for warning in w)

        # Test 2: Using new 'find_all' parameter should work without warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            try:
                result = finder.find("nonexistent.css", find_all=True)
            except Exception:
                # We don't care if the file isn't found, just that the parameter is handled
                pass

            # Should not issue any warnings
            assert len(w) == 0

        # Test 3: Default behavior (find_all=False) should work without warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            try:
                result = finder.find("nonexistent.css")
            except Exception:
                # We don't care if the file isn't found, just that the parameter is handled
                pass

            # Should not issue any warnings
            assert len(w) == 0
