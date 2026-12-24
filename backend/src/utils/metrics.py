from prometheus_client import Counter, Histogram

CACHE_OPS = Counter(
    "portal_cache_operations_total",
    "Redis cache hits and misses",
    ["entity", "result"],
)

BUSINESS_ACTIONS = Counter(
    "portal_business_actions_total",
    "Business events count",
    ["action"],
)

AUTH_EVENTS = Counter(
    "portal_auth_events_total",
    "Login attempts",
    ["status"],
)

DOC_UPLOAD_SIZE = Histogram(
    "portal_document_upload_bytes",
    "Size of uploaded files",
    ["category"],
    buckets=(10_240, 102_400, 1_048_576, 4_194_304, 8_388_608),
)
