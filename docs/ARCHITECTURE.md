# Architecture

```
 phones / laptops
        |
  private mesh VPN (no open ports)
        |
  chat site (Open WebUI)  -- accounts, approval, per-user files
        |
  model router (llama.cpp) -- one model in GPU memory at a time
        |
  tool services (127.0.0.1 only, sandboxed)
     text-to-speech | images | video
```

## Model router

Each model has a small profile file (`config/models/*.env`). At startup,
`router/make_router_ini.py` turns the profiles into a llama.cpp router
preset. The router keeps one model in GPU memory and swaps models when a
user picks a different one. Profiles whose model file is missing are
skipped, so a half-finished download never breaks startup.

## Tool services

Each tool (speech, images, video) is a small HTTP service:

- It listens on 127.0.0.1 only, so nothing outside the machine can reach it directly.
- It runs as a dedicated system user with no login and no administrator rights.
- systemd sandboxing (`ProtectHome`, `ProtectSystem=strict`, `PrivateTmp`, `NoNewPrivileges`) stops it from reading people's home folders or changing the system.
- The chat site calls it with a shared token, so other local programs cannot use it.

## People and isolation

Every person gets their own chat account and file library. A person who
also needs an AI agent with file access gets a separate operating-system
account, so their agent cannot read anyone else's files or keys.

## Not in this repository

Machine-specific settings, network addresses, keys and account files.
Each installation creates its own.
