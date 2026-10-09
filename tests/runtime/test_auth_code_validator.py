"""The OAuth code validator — the walls learned live (2026-10-09).

The login chain carries decoy ``code=ym_user_...`` params; an eager
listener once grabbed one, exchanged it and got InvalidCode. The real
code rides the REGISTERED redirect's path AND matches 3_<appkey>_.
"""

from mape.runtime.commands.auth_browser import valid_oauth_code

REDIRECT = "https://mape-hazel.vercel.app/v1/apis/aliexpress/callback"
KEY = "549672"


class TestValidOauthCode:
    def test_accepts_the_real_code_on_the_registered_path(self):
        url = (f"{REDIRECT}?code=3_{KEY}_NqYQmEhQbJbxpOzs40CB42lf123")
        assert valid_oauth_code(url, REDIRECT, KEY) == \
            "3_549672_NqYQmEhQbJbxpOzs40CB42lf123"

    def test_rejects_the_ym_user_decoy(self):
        """The live failure: ug-login carries code=ym_user_<uuid>."""
        url = ("https://www.aliexpress.com/p/ug-login-page/login.html"
               "?return_url=x&code=ym_user_762e35e2-57e1-4a00")
        assert valid_oauth_code(url, REDIRECT, KEY) is None

    def test_rejects_a_code_from_another_app(self):
        """The member SSO codes belong to app 500054, not ours."""
        url = f"{REDIRECT}?code=3_500054_WikRKY4BFtg4CNQlSqpU8Q5X1044"
        assert valid_oauth_code(url, REDIRECT, KEY) is None

    def test_rejects_the_right_code_on_the_wrong_path(self):
        url = ("https://www.aliexpress.com/some/other/path"
               f"?code=3_{KEY}_abc")
        assert valid_oauth_code(url, REDIRECT, KEY) is None

    def test_empty_redirect_still_requires_the_code_pattern(self):
        """No redirect configured: the appkey pattern is the only wall."""
        url = f"https://anything.example/cb?code=3_{KEY}_xyz"
        assert valid_oauth_code(url, "", KEY) == f"3_549672_xyz"

    def test_no_code_param_is_none(self):
        assert valid_oauth_code(REDIRECT, REDIRECT, KEY) is None
