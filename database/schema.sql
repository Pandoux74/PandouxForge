CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY,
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

INSERT OR IGNORE INTO team_members (team_id, user_id)
SELECT id, captain_id FROM teams;