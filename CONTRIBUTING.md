# Contributing

Thanks for considering a contribution.

1. Open an issue first for significant changes so the intended behaviour can be discussed.
2. Create a focused branch from the relevant development branch.
3. Keep changes small and preserve the existing per-camera behaviour unless the change explicitly targets it.
4. Add or update unit tests for state, alert cadence and API behaviour where practical.
5. Run:

   ```powershell
   uv sync
   uv run python -m unittest discover -s tests -v
   ```

6. Describe what changed, how it was tested, and any setup/configuration impact in the pull request.

Never include DVR credentials, API keys, Telegram tokens, n8n credential exports, camera snapshots or runtime logs in commits.
