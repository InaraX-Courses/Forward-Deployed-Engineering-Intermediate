"""B5a - The five daily metrics from the course, kept in memory."""
import math

PRICE_IN_PER_M = 0.50    # USD per million input tokens (hosted-model equivalent, used for cost tracking)
PRICE_OUT_PER_M = 1.50   # USD per million output tokens


class Metrics:
    def __init__(self):
        # TODO B5: store what you need
        raise NotImplementedError

    def record_case(self, route, latency_s, tokens_in, tokens_out, fallback=False):
        # TODO B5: append one record
        raise NotImplementedError

    def record_override(self, applicant_id, route, by):
        # TODO B5
        raise NotImplementedError

    def snapshot(self):
        """Return {"case_volume", "human_review_rate", "override_rate", "fallback_rate", "latency_p50_ms", "latency_p95_ms",
        "cost_per_case"}.

        human_review_rate = share of cases whose route is not ready_for_account_creation. override_rate = overrides / cases.
        Percentiles use nearest-rank on latencies converted to milliseconds. cost_per_case uses the PRICE_* constants.
        With zero cases every rate and cost is 0.0 and case_volume is 0 (no ZeroDivisionError).
        """
        # TODO B5: compute the metrics above
        raise NotImplementedError
