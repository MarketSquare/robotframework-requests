import os

from RequestsLibrary import RequestsLibrary
from utests import SCRIPT_DIR
from utests import mock


def build_mocked_session_common_request(alias='alias', url='http://mocking.rules',
                                        verify=None, cookies={}, timeout=None):
    keywords = RequestsLibrary()
    session = keywords.create_session(alias, url, verify=verify, cookies=cookies, timeout=timeout)
    # this prevents a real network call from being executed
    session.request = mock.MagicMock()
    return session, keywords._common_request


def test_common_request_file_descriptor_closing():
    session, m_common_request = build_mocked_session_common_request()
    with open(os.path.join(SCRIPT_DIR, '../atests/randombytes.bin'), 'rb') as f:
        m_common_request('get', session,
                         'http://mocking.rules', data=f)
        assert f.closed is True


def test_common_request_files_descriptor_closing_when_passed_as_files_param():
    session, m_common_request = build_mocked_session_common_request()
    with open(os.path.join(SCRIPT_DIR, '../atests/randombytes.bin'), 'rb') as f1:
        with open(os.path.join(SCRIPT_DIR, '../atests/data.json'), 'rb') as f2:
            m_common_request('get', session,
                             'http://mocking.rules', files={'randombytes': f1, 'data': f2})
            assert f1.closed is True
            assert f2.closed is True


def test_common_request_verify_override_true():
    session, m_common_request = build_mocked_session_common_request(verify=False)
    m_common_request('get', session, '/', verify=True)
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={}, verify=True)
    assert session.verify is False


def test_common_request_verify_override_false():
    session, m_common_request = build_mocked_session_common_request(verify=True)
    m_common_request('get', session, '/', verify=False)
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={}, verify=False)
    assert session.verify is True


def test_common_request_verify_true_default():
    session, m_common_request = build_mocked_session_common_request(verify=True)
    m_common_request('get', session, '/')
    assert session.verify is True
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={})


def test_common_request_verify_false_default():
    session, m_common_request = build_mocked_session_common_request(verify=False)
    m_common_request('get', session, '/')
    assert session.verify is False
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={})


def test_common_request_with_cookies_override():
    session, m_common_request = build_mocked_session_common_request()
    m_common_request('get', session, '/', cookies={'a': 1, 'b': 2})
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={'a': 1, 'b': 2})


def test_common_request_with_cookies_override_default():
    session, m_common_request = build_mocked_session_common_request(cookies={'a': 1, 'b': 2})
    m_common_request('get', session, '/', cookies={'a': 3, 'b': 4})
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={'a': 3, 'b': 4})


def test_common_request_with_cookies_default_only():
    session, m_common_request = build_mocked_session_common_request(cookies={'a': 1, 'b': 2})
    m_common_request('get', session, '/')
    session.request.assert_called_with('get','http://mocking.rules/', timeout=None, cookies={'a': 1, 'b': 2})


def test_common_request_with_float_timeout():
    session, m_common_request = build_mocked_session_common_request(timeout=123.4)
    m_common_request('get', session, '/')
    session.request.assert_called_with('get','http://mocking.rules/', timeout=123.4, cookies={})


def test_common_request_with_float_timeout_override():
    session, m_common_request = build_mocked_session_common_request(timeout=None)
    m_common_request('get', session, '/', timeout=123.4)
    session.request.assert_called_with('get','http://mocking.rules/', timeout=123.4, cookies={})


def test_common_request_with_touple_timeout():
    session, m_common_request = build_mocked_session_common_request(timeout=(123.4, 432.1))
    m_common_request('get', session, '/')
    session.request.assert_called_with('get','http://mocking.rules/', timeout=(123.4, 432.1), cookies={})


def test_common_request_with_touple_timeout_override():
    session, m_common_request = build_mocked_session_common_request(timeout=None)
    m_common_request('get', session, '/', timeout=(123.4, 432.1))
    session.request.assert_called_with('get','http://mocking.rules/', timeout=(123.4, 432.1), cookies={})


@mock.patch('requests.Session.request')
def test_common_request_uses_defaults_from_selected_session(request):
    keywords = RequestsLibrary()
    first = keywords.create_session('first', 'http://mocking.rules', timeout='5', cookies={'lang': 'en'})
    second = keywords.create_session('second', 'http://mocking.rules', timeout=('1', '2'), cookies={'lang': 'fr'})

    keywords._common_request('get', first, '/', timeout='3', cookies={})
    request.assert_called_with('get', 'http://mocking.rules/', timeout=3.0, cookies={})
    keywords._common_request('get', second, '/')
    request.assert_called_with('get', 'http://mocking.rules/', timeout=(1.0, 2.0), cookies={'lang': 'fr'})
    keywords._common_request('get', first, '/')
    request.assert_called_with('get', 'http://mocking.rules/', timeout=5.0, cookies={'lang': 'en'})


@mock.patch('requests.request')
def test_sessionless_request_ignores_session_defaults(request):
    keywords = RequestsLibrary()
    keywords.create_session('first', 'http://mocking.rules', timeout='5', cookies={'lang': 'en'})

    keywords._common_request('get', None, 'http://mocking.rules/')
    request.assert_called_with('get', 'http://mocking.rules/', timeout=None, cookies=None)
