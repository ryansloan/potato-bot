Potato Bot is a simple discord bot used in a small, private server.

# Channel/Role Membership
Server roles are used to manage channel membership. The bot allows all users to `/join` and `/leave` roles, entering and leaving channels.

# Event Alerts
It also posts event notifications to the server's system messages channel so the server's members have more awareness of upcoming events.

# Installing on a Discord Server
Given our use case, for simplicity this bot is setup such that a single running instance only attaches to one guild. If you want to develop using this bot, create a new discord application. Add your API Key and Guild ID to environment variables (as demonstrated in `.env-template`).

When you setup the discord application, the following settings are required:

- `applications.commands`
- `bot`
    - `Send Messages`
    - `View Channels`

# Build and Run the bot
Once your application is setup and invited to your target server, you can install requirements and activate the virtual env:
```bash
python3 -m venv .venv
source .venv/bin/install
pip3 install -r requirements.txt
```

And run the bot within the virtual env:

```bash
python3 main.py
```

# A note on bot roles
Role management requires that the bot's role is superior to the roles being managed. When the bot is installed, you may need to drag its role higher in the role list. (Almost certainly some way to automate this, but didn't need to for our use case).
