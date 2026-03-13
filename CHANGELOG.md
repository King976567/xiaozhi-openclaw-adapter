# Changelog

## [1.0.0] - 2026-03-13

### Added
- Initial release
- OpenAI-compatible API implementation (`/v1/chat/completions`)
- Health check endpoint (`/health`)
- Models list endpoint (`/v1/models`)
- Configuration via `config.yaml`
- Logging setup

### Changed
- **Major refactor**: Removed 2000+ lines of ASR/TTS code
- Simplified architecture: adapter now only does protocol conversion
- ASR/TTS delegated to xiaozhi-server

### Technical Details
- 150 lines of core code (vs 2000+ before)
- Dependencies: FastAPI, httpx, uvicorn, pydantic
- Forwards requests to OpenClaw Gateway at `http://127.0.0.1:8080`
