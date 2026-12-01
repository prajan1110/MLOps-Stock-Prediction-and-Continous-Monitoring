import socket

import backend_data
import backend_model


class FailingQuery:
    def __init__(self) -> None:
        self.calls = 0

    def table(self, _name):
        return self

    def select(self, *_args):
        return self

    def eq(self, *_args):
        return self

    def order(self, *_args, **_kwargs):
        return self

    def limit(self, *_args):
        return self

    def execute(self):
        self.calls += 1
        raise socket.gaierror(11001, "getaddrinfo failed")


class SuccessfulQuery(FailingQuery):
    def execute(self):
        self.calls += 1
        return type("Response", (), {"data": []})()


def test_supabase_dns_failure_opens_cooldown_and_reports_action(caplog, monkeypatch):
    client = FailingQuery()
    monkeypatch.setattr(backend_data, "supabase", client)
    monkeypatch.setattr(backend_data, "_database_retry_after", 0.0)
    monkeypatch.setattr(backend_data, "_database_last_error", None)

    assert backend_data.get_stock_data("AAPL").empty
    status = backend_data.get_database_status()
    assert status is not None
    assert "hostname could not be resolved" in status

    assert backend_data.get_stock_data("MSFT").empty
    assert client.calls == 1
    assert "working DNS and internet access" in caplog.text


def test_successful_database_request_clears_cooldown(monkeypatch):
    failing_client = FailingQuery()
    monkeypatch.setattr(backend_data, "supabase", failing_client)
    monkeypatch.setattr(backend_data, "_database_retry_after", 0.0)
    monkeypatch.setattr(backend_data, "_database_last_error", None)
    assert backend_data.get_stock_data("AAPL").empty

    healthy_client = SuccessfulQuery()
    monkeypatch.setattr(backend_data, "supabase", healthy_client)
    monkeypatch.setattr(backend_data, "_database_retry_after", 0.0)

    assert backend_data.get_stock_data("AAPL").empty
    assert backend_data.get_database_status() is None


def test_missing_supabase_client_reports_configuration_issue(monkeypatch):
    monkeypatch.setattr(backend_data, "supabase", None)
    monkeypatch.setattr(
        backend_data,
        "_database_configuration_error",
        "Supabase credentials are missing.",
    )

    assert backend_data.get_database_status() == "Supabase credentials are missing."
    assert not backend_data.is_database_request_allowed()


def test_training_cycle_skips_tickers_while_database_is_unavailable(monkeypatch, caplog):
    def fail_if_training_starts(_ticker):
        raise AssertionError("Training should not start while Supabase is unavailable")

    monkeypatch.setattr(backend_model, "is_database_request_allowed", lambda: False)
    monkeypatch.setattr(
        backend_model, "get_database_status", lambda: "Supabase hostname could not be resolved."
    )
    monkeypatch.setattr(backend_model, "train_and_predict_one_stock", fail_if_training_starts)

    assert backend_model.train_and_predict_all_stocks() == []
    assert "Skipping model training because Supabase is unavailable" in caplog.text
