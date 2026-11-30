CREATE TABLE IF NOT EXISTS security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    source TEXT NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT,
    description TEXT,
    raw_data TEXT
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    event_id INTEGER,
    rule_name TEXT NOT NULL,
    severity TEXT,
    description TEXT,
    FOREIGN KEY(event_id) REFERENCES security_events(id)
);

CREATE TABLE IF NOT EXISTS network_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    source_ip TEXT,
    destination_ip TEXT,
    destination_port INTEGER,
    protocol TEXT,
    user_agent TEXT,
    decision TEXT,
    reason TEXT
);

CREATE TABLE IF NOT EXISTS test_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    test_name TEXT NOT NULL,
    expected_result TEXT,
    actual_result TEXT,
    status TEXT,
    evidence TEXT
);
