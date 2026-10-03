"""Testes da blindagem: portas multipla e requisições controladas."""



from mape.api.attack_shield import (
    AuthFailureTracker,
    ConcurrentThrottle,
)


class TestConcurrentThrottle:
    def test_blocks_floods_at_the_ip(self):
        t = ConcurrentThrottle(max_concurrent_per_ip=3)
        ip = "1.2.3.4"
        assert t.acquire(ip) and t.acquire(ip) and t.acquire(ip)
        denied = t.acquire(ip)
        assert denied is False
        t.release(ip)
        assert t.acquire(ip) is True

    def test_release_allows_again(self):
        t = ConcurrentThrottle(max_concurrent_per_ip=2)
        assert t.acquire("x") is True
        assert t.acquire("x") is True
        assert t.acquire("x") is False
        t.release("x")
        assert t.acquire("x") is True


class TestAuthFailureTracker:
    def test_fifth_failure_temp_bans(self):
        tracker = AuthFailureTracker(window_seconds=10)
        ip = "5.6.7.8"
        for _ in range(4):
            d = tracker.record_failure(ip)
            assert d.is_banned is False
        fifth = tracker.record_failure(ip)
        assert fifth.is_banned is True

    def test_success_resets(self):
        tracker = AuthFailureTracker(window_seconds=10)
        ip = "9.9.9.9"
        tracker.record_failure(ip)
        tracker.record_success(ip)
        assert tracker.status(ip).attempts == 0

    def test_bans_escalate(self):
        tracker = AuthFailureTracker(window_seconds=10)
        ip = "3.3.3.3"
        tracker.record_failure(ip)
        tracker.record_failure(ip)
        tracker.record_failure(ip)
        tracker.record_failure(ip)
        first = tracker.record_failure(ip)
        level1_ban = first.banned_until
        # atacando de novo
        for _ in range(5):
            tracker.record_failure(ip)
        worse = tracker.record_failure(ip)
        assert worse.banned_until > level1_ban
