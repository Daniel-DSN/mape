"""O caminho conservador: sessão ativa + novo login → ambos revogados + notificação.

A regra é redutiva (conservadora) por decisão do produto: o atacante que
rouba o login do proprietário não está num twin-fight 挂机 — as duas side
são canceladas e o owner descobre. O funcionário novo junta de novo.
"""

import pytest

from mape.persistence import create_engine_from_config, run_migrations
from mape.security.auth import SessionManager, UserManager
from mape.security.session_policy import (
    SessionConflictError,
    SessionNotifier,
    open_session_with_policy,
)


@pytest.fixture
def managers(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "s.db")
    run_migrations(engine)
    return UserManager(engine), SessionManager(engine)


class TestConservativePolicy:
    def test_first_login_passes(self, managers):
        users, sessions = managers
        admin = users.bootstrap_admin("t1", "sub-1", "owner@store.com")
        raw, session = open_session_with_policy(sessions, admin, tier="free")
        assert sessions.resolve(raw) is not None

    def test_second_login_kills_both_and_notifies(self, managers):
        """Regra dura: nova tentativa com sessão viva = os dois caem fora."""
        users, sessions = managers
        admin = users.bootstrap_admin("t1", "sub-1", "owner@store.com")

        notified = []
        notifier = SessionNotifier(
            hook=lambda user, killed: notified.append((user.email, killed))
        )
        raw1, _ = open_session_with_policy(sessions, admin, tier="free", notifier=notifier)

        with pytest.raises(SessionConflictError):
            open_session_with_policy(sessions, admin, tier="free", notifier=notifier)

        # the law rules: everything is dead
        assert sessions.resolve(raw1) is None
        assert notified == [("owner@store.com", 1)]

    def test_same_rule_for_pro_tier(self, managers):
        """The tier doesn't weaken the rule: mesmo pro banheiro sai."""
        users, sessions = managers
        admin = users.bootstrap_admin("t1", "sub-1", "owner@store.com")
        raw1, _ = open_session_with_policy(sessions, admin, tier="pro")

        with pytest.raises(SessionConflictError):
            open_session_with_policy(sessions, admin, tier="pro")
        assert sessions.resolve(raw1) is None

    def test_login_after_conflict_logs_in_normally(self, managers):
        """Depois do conflito (morte dupla), o usuário re-acessa normal."""
        users, sessions = managers
        admin = users.bootstrap_admin("t1", "sub-1", "owner@store.com")
        raw1, _ = open_session_with_policy(sessions, admin, tier="free")

        with pytest.raises(SessionConflictError):
            open_session_with_policy(sessions, admin, tier="free")

        # ambas morrem... agora: logar de novo, sem medo de nada ativo
        raw2, session = open_session_with_policy(sessions, admin, tier="free")
        assert sessions.resolve(raw2) is not None

    def test_logout_and_login_same_day(self, managers):
        """A saída limpa gera outra entrada limpa — nunca punição."""
        users, sessions = managers
        admin = users.bootstrap_admin("t1", "sub-1", "owner@store.com")
        raw1, _ = open_session_with_policy(sessions, admin)
        sessions.logout(raw1)
        raw2, _ = open_session_with_policy(sessions, admin)
        assert sessions.resolve(raw2) is not None
