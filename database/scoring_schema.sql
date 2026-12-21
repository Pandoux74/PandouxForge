CREATE TABLE IF NOT EXISTS tournament_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER NOT NULL,
    match_number INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_by TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finalized_at DATETIME,

    CHECK (match_number > 0),
    CHECK (status IN ('open', 'finalized')),

    UNIQUE (tournament_id, match_number),
    UNIQUE (id, tournament_id),

    FOREIGN KEY (tournament_id)
        REFERENCES tournaments(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS match_results (
    match_id INTEGER NOT NULL,
    tournament_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    placement INTEGER NOT NULL,
    kills INTEGER NOT NULL,
    placement_points INTEGER NOT NULL,
    recorded_by TEXT NOT NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (placement BETWEEN 1 AND 20),
    CHECK (kills >= 0),
    CHECK (placement_points BETWEEN 0 AND 12),

    PRIMARY KEY (match_id, team_id),

    UNIQUE (match_id, placement),

    FOREIGN KEY (match_id, tournament_id)
        REFERENCES tournament_matches(id, tournament_id)
        ON DELETE CASCADE,

    FOREIGN KEY (tournament_id, team_id)
        REFERENCES tournament_registrations(tournament_id, team_id)
        ON DELETE RESTRICT
);