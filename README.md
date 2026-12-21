# ArenaForge

> Build. Compete. Conquer.

![Status](https://img.shields.io/badge/Status-In_Development-orange)
![Version](https://img.shields.io/badge/Version-v0.1.0--dev-7C3AED)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Discord](https://img.shields.io/badge/Discord-5865F2?logo=discord&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![ArenaForge CI](https://github.com/Pandoux74/PandouxForge/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green)

## Project Overview

ArenaForge is an independently developed esports tournament
management platform combining a Discord bot, a database
and a future web application.

The project focuses on modular architecture, secure access
control, persistent data management and automated testing.

## Current Features

- Discord slash commands
- Dynamic help center
- Team creation and management
- Persistent SQLite database
- Team profiles and roster management
- Invitation-based team registration
- Invitation expiration
- Captain permission verification
- Ownership transfer
- Confirmed team deletion
- Server-specific data isolation
- Automated repository tests
- GitHub Actions workflow

## Discord Commands

| Command | Description |
|---------|-------------|
| `/ping` | Check bot latency |
| `/help` | Display available commands |
| `/team create` | Create an esports team |
| `/team list` | List registered teams |
| `/team info` | Display team information |
| `/team members` | Display team members |
| `/team invite` | Invite a player |
| `/team join` | Accept an invitation |
| `/team leave` | Leave a team |
| `/team kick` | Remove a team member |
| `/team transfer` | Transfer team ownership |
| `/team delete` | Permanently delete a team |

## Tech Stack

### Currently implemented

- Python 3.14
- Discord.py
- SQLite
- Python-dotenv
- Unittest
- Git and GitHub
- GitHub Actions
- Linux / WSL

### Planned technologies

- FastAPI
- PostgreSQL
- HTML / CSS / JavaScript

## Project Structure

```text
ArenaForge/
├── .github/
│   └── workflows/
│       └── tests.yml
├── bot/
│   ├── commands/
│   │   ├── general.py
│   │   ├── teams.py
│   │   ├── members.py
│   │   ├── invitations.py
│   │   ├── roster_actions.py
│   │   └── ownership.py
│   └── main.py
├── database/
│   ├── schema.sql
│   ├── init_db.py
│   ├── team_repository.py
│   ├── invitation_repository.py
│   ├── membership_repository.py
│   └── ownership_repository.py
├── tests/
│   └── test_teams.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

From the project directory, create and activate
a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Create the environment configuration:

```bash
cp .env.example .env
```

Add your own Discord bot token to the `.env` file.

Initialize the database:

```bash
python -m database.init_db
```

Start the bot:

```bash
python -m bot.main
```

## Testing

Run the automated repository tests:

```bash
python -m unittest discover -s tests -v -b
```

The tests use temporary databases to avoid modifying
real application data.

Discord integration testing is ongoing.

## Security Practices

- Environment variables for sensitive credentials
- Parameterized SQL queries
- Input validation
- Server-specific data isolation
- Captain-based authorization
- Invitation expiration
- Database transactions
- Foreign key constraints
- Explicit confirmation for destructive actions
- Exclusion of local databases and secrets from Git

## Roadmap

- [x] Project initialization
- [x] Discord bot connection
- [x] Modular command architecture
- [x] SQLite database
- [x] Team management
- [x] Member management
- [x] Invitation system
- [x] Automated repository tests
- [x] CI workflow configuration
- [ ] Complete Discord integration testing
- [ ] Tournament management
- [ ] Match scheduling
- [ ] Ranking system
- [ ] REST API
- [ ] Web dashboard
- [ ] PostgreSQL migration
- [ ] Production deployment

## Project Status

ArenaForge is currently an early development prototype.

Production security auditing, game-specific roster limits
and historical tournament data management are planned.

## Author

**Océane Marcellin — Pandoux74**

GitHub: https://github.com/Pandoux74

Developed as an independent software development project,
with a focus on backend development, esports and cybersecurity.