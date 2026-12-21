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
management platform combining a Discord bot, a persistent
database and a future web application.

The project aims to simplify esports competition organization,
team management and tournament registration through a modular
and security-focused architecture.

ArenaForge is also a personal learning project focused on
software development, database management, automated testing
and cybersecurity.

## Current Features

### General

- Discord slash commands
- Dynamic help center
- Bot latency monitoring
- Modular Python architecture
- Persistent SQLite database
- Automated testing
- Continuous integration with GitHub Actions

### Team Management

- Team creation and listing
- Detailed team profiles
- Team roster management
- Invitation-based membership
- Invitation expiration
- Team membership validation
- Captain-based permissions
- Ownership transfer
- Confirmed team deletion
- Server-specific data isolation

### Tournament Management

- Tournament creation
- Competition format selection
- Tournament listing and detailed information
- Team registration and withdrawal
- Participant listing
- Tournament capacity validation
- Duplicate registration prevention
- Game compatibility verification
- Organizer-based permissions
- Tournament lifecycle management
- Automatic available-slot calculation

## Discord Commands

### General Commands

| Command | Description |
|---------|-------------|
| `/ping` | Check bot latency |
| `/help` | Display available commands |

### Team Commands

| Command | Description |
|---------|-------------|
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

### Tournament Commands

| Command | Description |
|---------|-------------|
| `/tournament create` | Create an esports tournament |
| `/tournament list` | List available tournaments |
| `/tournament info` | Display tournament information |
| `/tournament register` | Register a team |
| `/tournament unregister` | Withdraw a team |
| `/tournament teams` | Display registered teams |
| `/tournament start` | Start a tournament |
| `/tournament finish` | Finish a tournament |
| `/tournament cancel` | Cancel a tournament |

## Tournament Formats

ArenaForge supports the selection of three competition formats:

| Format | Description |
|--------|-------------|
| Battle Royale | Placement and elimination-based competition |
| Single Elimination | Knockout tournament structure |
| Round Robin | League-style competition |

Format selection is implemented.

Format-specific match scheduling, scoring and ranking systems
are planned for upcoming development milestones.

## Tournament Lifecycle

```mermaid
flowchart TD
    A[OPEN] --> B[RUNNING]
    B --> C[FINISHED]
    A --> D[CANCELLED]
    B --> D

    style A fill:#166534,color:#ffffff
    style B fill:#7C3AED,color:#ffffff
    style C fill:#475569,color:#ffffff
    style D fill:#B91C1C,color:#ffffff
```

- OPEN: Team registration is available.
- RUNNING: Tournament has started and registrations are closed.
- FINISHED: Tournament is completed.
- CANCELLED: Tournament has been cancelled.

## Database Architecture

ArenaForge currently uses five application tables.

```mermaid
erDiagram
    TEAMS ||--o{ TEAM_MEMBERS : contains
    TEAMS ||--o{ TEAM_INVITATIONS : creates
    TEAMS ||--o{ TOURNAMENT_REGISTRATIONS : registers
    TOURNAMENTS ||--o{ TOURNAMENT_REGISTRATIONS : contains
```

- `teams`: Esports team information.
- `team_members`: Team membership relationships.
- `team_invitations`: Pending and expiring invitations.
- `tournaments`: Tournament information and status.
- `tournament_registrations`: Tournament participants.

The database uses foreign key constraints, transactions,
automatically generated identifiers and server-specific
data relationships.

## Tech Stack

### Currently Implemented

- Python 3.14
- Discord.py
- SQLite
- Python-dotenv
- Unittest
- Git and GitHub
- GitHub Actions
- Linux / WSL

### Planned Technologies

- FastAPI
- PostgreSQL
- HTML
- CSS
- JavaScript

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
│   │   ├── ownership.py
│   │   ├── tournaments.py
│   │   ├── tournament_views.py
│   │   ├── registrations.py
│   │   ├── tournament_participants.py
│   │   └── tournament_control.py
│   └── main.py
├── database/
│   ├── schema.sql
│   ├── init_db.py
│   ├── migrate_team_ids.py
│   ├── team_repository.py
│   ├── invitation_repository.py
│   ├── membership_repository.py
│   ├── ownership_repository.py
│   ├── tournament_repository.py
│   ├── tournament_queries.py
│   ├── registration_repository.py
│   └── tournament_lifecycle.py
├── tests/
│   ├── test_teams.py
│   ├── test_tournaments.py
│   └── test_migrations.py
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Installation

### Clone the Repository

```bash
git clone https://github.com/Pandoux74/PandouxForge.git
cd PandouxForge
```

### Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure Environment Variables

```bash
cp .env.example .env
```

Add your own Discord bot token to the `.env` file.

Never publish or share your Discord token.

### Initialize a New Database

```bash
python -m database.init_db
```

### Start ArenaForge

```bash
python -m bot.main
```

## Database Migration

For existing databases created before the team ID migration,
stop the bot and back up the SQLite database first.

Run the migration:

```bash
python -m database.migrate_team_ids
```

Then initialize the updated schema:

```bash
python -m database.init_db
```

The migration preserves existing team data and configures
AUTOINCREMENT identifiers to prevent automatic ID reuse
after future deletions.

## Automated Testing

ArenaForge currently includes 30 automated test cases.

| Test Module | Test Cases |
|-------------|-----------:|
| Team Management | 12 |
| Tournament Management | 15 |
| Database Migrations | 3 |
| Total | 30 |

Run all tests:

```bash
python -m unittest discover -s tests -v -b
```

Tests use temporary databases to avoid modifying real
application data.

Discord integration testing is ongoing.

## Continuous Integration

GitHub Actions automatically runs the following checks
on pushes and pull requests:

- Python environment setup
- Dependency installation
- Python syntax verification
- Automated database and application tests

The workflow does not require the Discord bot token.

## Security Practices

- Environment variables for sensitive credentials
- Parameterized SQL queries
- Input validation
- Role-based authorization
- Server-specific data isolation
- Captain permission verification
- Organizer permission verification
- Invitation expiration
- Database transactions
- Foreign key constraints
- Registration capacity validation
- Explicit confirmation for destructive actions
- Local database and secret exclusion from Git

## Development Workflow

ArenaForge follows a branch-based development workflow:

1. Create a development branch.
2. Implement new features.
3. Run automated tests.
4. Push the development branch.
5. Open a pull request.
6. Verify CI checks.
7. Merge into the main branch.

## Roadmap

### Foundation

- [x] Project initialization
- [x] Discord bot connection
- [x] Modular command architecture
- [x] SQLite database
- [x] Automated repository tests
- [x] GitHub Actions CI

### Team Management

- [x] Team creation and listing
- [x] Team profiles
- [x] Member management
- [x] Invitation system
- [x] Ownership transfer
- [x] Team deletion
- [ ] Complete Discord integration testing

### Tournament Management

- [x] Tournament creation
- [x] Format selection
- [x] Tournament registration
- [x] Tournament withdrawal
- [x] Participant listing
- [x] Tournament lifecycle management
- [ ] Game-specific roster validation
- [ ] Tournament roster locking
- [ ] Match scheduling
- [ ] Battle Royale scoring
- [ ] Tournament rankings
- [ ] Elimination brackets

### Web Platform

- [ ] REST API
- [ ] User authentication
- [ ] Administration dashboard
- [ ] Web frontend
- [ ] PostgreSQL migration
- [ ] Production deployment

## Known Limitations

ArenaForge is currently an early development prototype.

- Tournament starts and finishes are controlled manually.
- Game-specific team size validation is not implemented.
- Tournament rosters are not locked during competitions.
- Teams referenced by tournament registrations cannot be
  permanently deleted without handling their participation data.
- Format-specific match generation and scoring are pending.
- A complete production security audit has not been performed.

## License

This project is distributed under the MIT License.

See the [LICENSE](LICENSE) file for more information.

## Author

**Océane Marcellin — Pandoux74**

GitHub: https://github.com/Pandoux74

Independent software development project focused on esports,
backend development, database management and cybersecurity.

---

**ArenaForge — Build. Compete. Conquer.**