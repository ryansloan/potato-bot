Potato Bot is a simple discord bot used in a small, private server.

# Channel/Role Membership
Server roles are used to manage channel membership. The bot allows all users to `/join` and `/leave` roles, entering and leaving channels.

# Event Alerts
It also posts event notifications to the server's system messages channel so the server's members have more awareness of upcoming events.

Each notification starts a thread for talking with attendees. The event's creator is added to the thread, and so is anyone who marks themselves as interested. Threads stay open until the event is over.

# Installing on a Discord Server
Given our use case, for simplicity this bot is setup such that a single running instance only attaches to one guild. If you want to develop using this bot, create a new discord application. Add your API Key and Guild ID to environment variables (as demonstrated in `.env-template`).

When you setup the discord application, the following settings are required:

- `applications.commands`
- `bot`
    - `Send Messages`
    - `View Channels`
    - `Read Message History`
    - `Create Public Threads`
    - `Send Messages in Threads`
    - `Manage Roles`
- `Server Members Intent` (under Privileged Gateway Intents on the application's Bot page)

If the bot is already installed, grant any missing permissions to its role in the server's settings.

# Build and Run the bot
Once your application is setup and invited to your target server, you can install requirements and activate the virtual env:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
```

And run the bot within the virtual env:

```bash
python3 main.py
```

# A note on bot roles
Role management requires that the bot's role is superior to the roles being managed. When the bot is installed, you may need to drag its role higher in the role list. (Almost certainly some way to automate this, but didn't need to for our use case).
