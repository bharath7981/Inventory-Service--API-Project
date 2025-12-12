from contextvars import ContextVar

client_id_ctx = ContextVar("client_id", default=None)
request_id_ctx = ContextVar("request_id", default=None)
transaction_id_ctx = ContextVar("transaction_id", default=None)
