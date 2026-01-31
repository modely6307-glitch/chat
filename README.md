# OpenClaw Docker Setup

This setup allows you to run [OpenClaw](https://openclaw.ai/) in a Docker container with Telegram integration, Browser control (with remote debugging), and Gemini model support.

## Prerequisites

1.  **Clone the OpenClaw repository**:
    ```bash
    git clone https://github.com/openclaw/openclaw.git
    cd openclaw
    ```
2.  **Copy the provided files** (`Dockerfile`, `docker-compose.yml`, `.env.example`) into the root of the `openclaw` directory.

## Setup Instructions

### 1. Configuration
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```
*   **Telegram**: Get a bot token from [@BotFather](https://t.me/BotFather).
*   **Gemini**: Get an API key from Google AI Studio. You may need to configure OpenClaw to use the OpenAI-compatible endpoint or OpenRouter if Gemini native support is not yet in the CLI wizard.

### 2. Build the Image
Build the Docker image. This may take a few minutes as it compiles OpenClaw from source.
```bash
docker compose build
```

### 3. Onboarding (First Run)
Run the onboarding wizard to initialize configuration and authentication.
```bash
docker compose run --rm openclaw-cli onboard
```
Follow the prompts.
*   Select **Node** runtime if asked.
*   For **Auth**, you can setup your model provider here.

### 4. Connect Telegram
If you didn't set up Telegram during onboarding, run:
```bash
# Replace <YOUR_BOT_TOKEN> with your actual token
docker compose run --rm openclaw-cli channels add --channel telegram --token "<YOUR_BOT_TOKEN>"
```

### 5. Configure Gemini (Model)
If you want to use Gemini, you may need to set it as the default model.
If using Google's OpenAI-compatible endpoint:
```bash
# Example configuration command (adjust based on OpenClaw CLI options)
docker compose run --rm openclaw-cli configure --section models --key openai.baseUrl --value "https://generativelanguage.googleapis.com/v1beta/openai/"
docker compose run --rm openclaw-cli configure --section models --key openai.apiKey --value "<YOUR_GEMINI_KEY>"
```
*Note: Check OpenClaw documentation for the exact provider configuration command for Gemini/Google.*

### 6. Start the Gateway
Start the main OpenClaw gateway in the background:
```bash
docker compose up -d openclaw-gateway
```

## Accessing the Bot

*   **Dashboard**: Open [http://localhost:18789](http://localhost:18789)
*   **Browser Debugging**: Open [http://localhost:9222](http://localhost:9222) (Chrome DevTools Protocol)
*   **Browser View (noVNC)**: If enabled, open [http://localhost:6080](http://localhost:6080)

## Security
*   **Keys**: All keys are stored in the `.env` file or the `openclaw_config` Docker volume. Ensure `.env` is not shared.
*   **Isolation**: The bot runs inside a Docker container. The browser runs inside this container (or a sibling sandbox), isolating it from your host machine.
*   **Port Exposure**: Ports 18789, 9222, and 6080 are exposed to your localhost.

## Troubleshooting
*   **Logs**: View logs with `docker compose logs -f openclaw-gateway`.
*   **Rebuild**: If you update the code or config, run `docker compose build`.
