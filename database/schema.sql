CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL,
    tag TEXT NOT NULL,
    tag_key TEXT NOT NULL,
    game TEXT NOT NULL,
    game_key TEXT NOT NULL,
    captain_id TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (guild_id, game_key, name_key),
    UNIQUE (guild_id, game_key, tag_key)
);

CREATE TABLE IF NOT EXISTS team_members (
    team_id INTEGER NOT NULL,
    user_id TEXT NOT NULL,
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (team_id, user_id),

    FOREIGN KEY (team_id)
        REFERENCES teams(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS team_invitations (
    team_id INTEGER NOT NULL,
    user_id TEXT NOT NULL,
    invited_by TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,

    PRIMARY KEY (team_id, user_id),

    FOREIGN KEY (team_id)
        REFERENCES teams(id)
        ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_teams_scope
ON teams(id, guild_id, game_key);

CREATE TABLE IF NOT EXISTS tournaments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL,
    game TEXT NOT NULL,
    game_key TEXT NOT NULL,
    organizer_id TEXT NOT NULL,
    format TEXT NOT NULL,
    max_teams INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (guild_id, game_key, name_key),
    UNIQUE (id, guild_id, game_key),

    CHECK (max_teams BETWEEN 2 AND 256),

    CHECK (format IN (
        'battle_royale',
        'single_elimination',
        'round_robin'
    )),

    CHECK (status IN (
        'open',
        'running',
        'finished',
        'cancelled'
    ))
);

CREATE TABLE IF NOT EXISTS tournament_registrations (
    tournament_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    guild_id TEXT NOT NULL,
    game_key TEXT NOT NULL,
    registered_by TEXT NOT NULL,
    registered_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (tournament_id, team_id),

    FOREIGN KEY (tournament_id, guild_id, game_key)
        REFERENCES tournaments(id, guild_id, game_key)
        ON DELETE CASCADE,

    FOREIGN KEY (team_id, guild_id, game_key)
        REFERENCES teams(id, guild_id, game_key)
        ON DELETE RESTRICT
);

INSERT OR IGNORE INTO team_members (team_id, user_id)
SELECT id, captain_id FROM teams;