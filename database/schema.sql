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