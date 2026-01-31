# Base image with Python and Playwright pre-installed
FROM mcr.microsoft.com/playwright/python:v1.41.0-jammy

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ src/

# Create a non-root user for security
RUN useradd -m clawd && \
    chown -R clawd:clawd /app

# Switch to non-root user
USER clawd

# Expose Chrome Remote Debugging Port
EXPOSE 9222

# Set entrypoint
CMD ["python", "-m", "src.main"]
