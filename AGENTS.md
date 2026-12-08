# AI Project Development Guidelines

## Project Structure
- Keep application code inside src/.
- Keep automated tests inside tests/.
- Use the src package layout.

## Python Standards
- Use Python 3.12 or later.
- Add type hints to functions and methods.
- Use Pydantic for configuration and data validation.
- Use async/await for asynchronous I/O.

## Security
- Never hardcode API keys or passwords.
- Load secrets from environment variables.
- Never commit .env files.

## Testing
- Write automated tests using pytest.
- Mock external HTTP requests using respx.
- Run tests before committing changes.

## Code Quality
- Use Ruff for linting and formatting.
- Run pre-commit checks before Git commits.