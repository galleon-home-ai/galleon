# Galleon

Galleon is a private AI server for a household. One refurbished workstation with a consumer graphics card runs open-weight models locally and serves them to a few people through a private chat site. Conversations never go to a cloud AI service, and there is no monthly bill.

This repository shows the core pieces of a working setup. It is an early public release. The goal is a hands-off installer and a plain-language guide so that people without a technical background can run their own.

## What a Galleon server does

- **Local chat models.** llama.cpp in router mode serves several open-weight models (14B to 35B parameters) and loads each one on demand. On a 16 GB consumer GPU, a 27B model answers at about 30 tokens per second.
- **A private chat site** for invited people, built on Open WebUI, with approval for new accounts and a separate file library for each person.
- **Offline tools** such as text-to-speech, image generation and short video generation, each running as its own sandboxed service.
- **Remote access** from phones through a private mesh VPN, with no open router ports.

## What is in this repository

| Path | Contents |
|---|---|
| `router/make_router_ini.py` | Builds the llama.cpp router configuration from one small profile file per model |
| `config/models/example.env` | Example model profile |
| `tools/tts_service.py` | Offline text-to-speech service with an OpenAI-compatible endpoint |
| `systemd/` | Example service files, including the sandbox settings used for tools |
| `docs/ARCHITECTURE.md` | How the parts fit together and the security model |

## Hardware used so far

- A used workstation with 32 GB of RAM
- AMD Radeon RX 7800 XT (16 GB), driven through Vulkan
- Ubuntu 24.04 LTS

## Roadmap

1. Hands-off installer for a reference machine
2. Tested hardware list at several budgets, with AMD and NVIDIA support
3. Plain-language owner guide
4. Automatic updates and backups that a non-technical owner can trust

## License

MIT. See `LICENSE`.
