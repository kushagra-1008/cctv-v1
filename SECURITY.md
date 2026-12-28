# Security Policy

This project interacts with private cameras, DVR credentials, Telegram and a local control API. Treat configuration and logs as potentially sensitive.

## Supported version

Security fixes should target the actively maintained development branch. If you are running a personal fork, review its changes before deployment.

## Reporting a vulnerability

Please do not open a public issue containing credentials, camera URLs, private images, network details or an exploit. Contact the repository owner privately through GitHub's profile contact options and include:
- A concise description and impact.
- Steps to reproduce using a test environment.
- Any suggested mitigation.

## Deployment guidance

- Keep `.env` out of version control.
- Use a long, random `CONTROL_API_KEY` and rotate it if exposed.
- Rotate DVR passwords, Telegram bot tokens and tunnel tokens if they have been committed or disclosed.
- Do not expose port `8765` to the public internet.
- Restrict access to n8n and Telegram control workflows to intended operators.
- Treat exported n8n workflow JSON as sensitive until credentials and private identifiers have been removed.
