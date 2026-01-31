FROM node:22-bookworm

# Install Bun (required for build scripts)
RUN curl -fsSL https://bun.sh/install | bash
ENV PATH="/root/.bun/bin:${PATH}"

RUN corepack enable

# Install Chromium for local browser tool usage
# We install chromium so the 'browser' tool can run directly in this container
RUN apt-get update && apt-get install -y chromium && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Cache dependencies unless package metadata changes
# These files exist in the OpenClaw repository
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml .npmrc ./
COPY ui/package.json ./ui/package.json
COPY scripts ./scripts

RUN pnpm install --frozen-lockfile

COPY . .

# Build the project and UI
RUN pnpm build
RUN pnpm ui:install
RUN pnpm ui:build

ENV NODE_ENV=production
# Set Puppeteer/Playwright to use installed Chromium if needed
ENV CHROME_PATH=/usr/bin/chromium
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=true

# Expose ports:
# 18789: OpenClaw Dashboard / Gateway
# 9222: Chrome Remote Debugging (CDP)
# 6080: noVNC (if enabled for browser view)
EXPOSE 18789 9222 6080

# Start the gateway
CMD ["node", "dist/index.js", "gateway", "--port", "18789", "--verbose"]
