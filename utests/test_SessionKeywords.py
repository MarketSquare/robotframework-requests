import unittest
from unittest.mock import Mock

from RequestsLibrary import compat
from RequestsLibrary.RequestsKeywords import RequestsKeywords
from RequestsLibrary.SessionKeywords import SessionKeywords


def test_session_class_extends_keywords_class():
    keywords = SessionKeywords()
    assert isinstance(keywords, RequestsKeywords)


class TestUrlLibWarnings(unittest.TestCase):

    def test_get_default_retry_method_list_not_raise_warning(self):
        with self.assertRaises(AssertionError):
            with self.assertWarns(DeprecationWarning):
                DEFAULT_RETRY_METHOD_LIST = compat.RetryAdapter.get_default_allowed_methods()
                assert "GET" in DEFAULT_RETRY_METHOD_LIST

    def test_init_retry_adapter_not_raise_warning(self):
        with self.assertRaises(AssertionError):
            with self.assertWarns(DeprecationWarning):
                compat.RetryAdapter(total=1,
                                    backoff_factor=1,
                                    status_forcelist=[500],
                                    allowed_methods=['GET'])

    def test_create_session_retry_not_raise_warning(self):
        keywords = SessionKeywords()
        with self.assertRaises(AssertionError):
            with self.assertWarns(DeprecationWarning):
                keywords.create_session('alias', 'http://mocking.rules')

class TestDeleteSession(unittest.TestCase):
    def test_delete_one_session(self):
        keywords = SessionKeywords()
        first = keywords.create_session("first", "https://example.org")
        other = keywords.create_session("second", "https://example.org")
        first.close = Mock()
        other.close = Mock()

        keywords.delete_session("FIRST")
        first.close.assert_called_once_with()
        other.close.assert_not_called()
        self.assertFalse(keywords.session_exists("first"))
        self.assertTrue(keywords.session_exists("second"))
        keywords.update_session("second", headers={"X-Test": "ok"})
        self.assertEqual(other.headers["X-Test"], "ok")

        with self.assertRaises(RuntimeError):
            keywords.delete_session("missing")
        keywords.delete_all_sessions()
        first.close.assert_called_once_with()
        other.close.assert_called_once_with()

    def test_delete_last_and_reuse_alias(self):
        keywords = SessionKeywords()
        keywords.create_session("one", "https://example.org")
        keywords.delete_session("one")
        self.assertFalse(keywords.session_exists("one"))
        keywords.create_session("one", "https://example.org")
        self.assertTrue(keywords.session_exists("one"))
        keywords.delete_all_sessions()

    def test_delete_does_not_restore_a_shadowed_alias(self):
        keywords = SessionKeywords()
        keywords.create_session("one", "https://example.org")
        keywords.create_session("one", "https://example.net")
        keywords.delete_session("one")
        self.assertFalse(keywords.session_exists("one"))
        keywords.delete_all_sessions()
