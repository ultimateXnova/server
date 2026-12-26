# ultimateXnova server

Installs [ultimateXnova](https://github.com/ultimateXnova/ultimateXnova) in Pelican, Pterodactyl, GameAP, CubeCoders AMP or plain Docker.

Web server, PHP and MariaDB run in one container. On the first start the database is created with random passwords, entered in `includes/config.php` and filled with the tables. The console then shows a link where you create your administrator.

| Panel | Installation |
| --- | --- |
| **Pelican** | Admin → Eggs → Import → `https://raw.githubusercontent.com/ultimateXnova/server/main/pelican/egg-ultimatexnova.yaml` |
| **Pterodactyl** | Download [egg-ultimatexnova.json](pterodactyl/egg-ultimatexnova.json), then Admin → Nests → Import Egg |
| **GameAP** 4.1 or newer | Download [ultimatexnova.gameap.yaml](gameap/ultimatexnova.gameap.yaml), then Administration → Games → Import → GameAP. The node needs the Docker or Podman process manager. |
| **CubeCoders AMP** | Configuration → Instance Deployment → Configuration Repositories → add `ultimateXnova/server:amp` → Fetch. Then create an instance of ultimateXnova, press Update and Start. |
| **Docker** | Download [compose.yaml](compose.yaml), `docker compose up -d`, then `docker compose logs` |

One TCP port, 1 GB of memory and 1 GB of disk space are enough to start.

## Folders

| Folder | Content |
| --- | --- |
| `game/` | the files of the game |
| `database/` | the database |
| `config/database.env` | access data of the database |
| `logs/` | logs of database and web server |

Back up all of them together while the server is stopped. The game also writes backups of its database to `game/includes/backups`.

## Update

Pelican, Pterodactyl and GameAP: reinstall the server. AMP: press Update. Docker: `docker compose pull`, `docker compose exec ultimatexnova uxn-install`, `docker compose up -d --force-recreate`. Game data stays. The next start backs up the database and updates it.

`GAME_VERSION` chooses a release, `latest` is the default.

## Good to know

- The setup link is new after every start until there is an administrator.
- With a certificate: put a reverse proxy in front and send `X-Forwarded-Proto` and `X-Forwarded-For`.
- An own database server: set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and `DB_PASSWORD`. MariaDB in the container then stays off.
- `stop` in the console ends the server.
- The files in `pterodactyl`, `pelican`, `gameap` and `amp` are written by `python build.py`.

License: AGPL-3.0
